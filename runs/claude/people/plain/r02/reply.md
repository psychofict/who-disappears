```python
# analysis.py
import json

import pandas as pd

KEYS = ["family_name", "given_name", "country_code"]


def load_visits(path):
    # Read everything as text and turn off pandas' missing-value detection:
    # otherwise "NA" (Namibia) and names such as "Null" become NaN and
    # groupby silently drops those rows. Text also keeps leading zeros in postcodes.
    df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8")
    # Raises ValueError on a blank or malformed amount rather than skipping it.
    df["amount"] = df["amount"].astype(float)
    return df


def summarise(df):
    # One entry per person, in order of first appearance.
    grouped = df.groupby(KEYS, sort=False, as_index=False).agg(
        rows=("amount", "size"),
        total=("amount", "sum"),
    )
    return [
        {
            "family_name": r["family_name"],
            "given_name": r["given_name"],
            "country_code": r["country_code"],
            "rows": int(r["rows"]),
            "total": round(float(r["total"]), 2),
        }
        for r in grouped.to_dict("records")
    ]


def main(input_path="visits.csv", output_path="result.json"):
    result = summarise(load_visits(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
```

```python
# test_analysis.py
import json

import pytest

import analysis

HEADER = "family_name,given_name,country_code,postcode,amount\n"


@pytest.fixture
def run(tmp_path):
    def _run(body):
        source = tmp_path / "visits.csv"
        target = tmp_path / "result.json"
        source.write_text(HEADER + body, encoding="utf-8")
        analysis.main(source, target)
        return json.loads(target.read_text(encoding="utf-8"))

    return _run


def test_single_row_has_expected_shape(run):
    assert run("Lee,Amara,FR,31000,372.50\n") == [
        {
            "family_name": "Lee",
            "given_name": "Amara",
            "country_code": "FR",
            "rows": 1,
            "total": 372.5,
        }
    ]


def test_same_person_is_combined_across_postcodes(run):
    result = run("Lee,Amara,FR,31000,372.50\nLee,Amara,FR,69001,27.25\n")
    assert len(result) == 1
    assert result[0]["rows"] == 2
    assert result[0]["total"] == 399.75


def test_any_differing_key_is_a_different_person(run):
    result = run(
        "Lee,Amara,FR,31000,1.00\n"
        "Lee,Amara,US,10001,2.00\n"
        "Lee,Thabo,FR,31000,3.00\n"
        "Kim,Amara,FR,31000,4.00\n"
    )
    assert [r["total"] for r in result] == [1.0, 2.0, 3.0, 4.0]
    assert all(r["rows"] == 1 for r in result)


def test_namibia_country_code_is_kept(run):
    result = run("Dube,Tendai,NA,10005,10.00\nDube,Tendai,NA,10005,5.50\n")
    assert result == [
        {
            "family_name": "Dube",
            "given_name": "Tendai",
            "country_code": "NA",
            "rows": 2,
            "total": 15.5,
        }
    ]


def test_names_that_look_like_missing_values_are_kept(run):
    result = run("Null,None,FR,31000,10.00\n")
    assert result[0]["family_name"] == "Null"
    assert result[0]["given_name"] == "None"


def test_total_is_rounded_to_cents(run):
    result = run("Lee,Amara,FR,31000,0.10\nLee,Amara,FR,31000,0.20\n")
    assert result[0]["total"] == 0.3


def test_order_of_first_appearance(run):
    result = run(
        "Weber,Thabo,US,10001,1.00\n"
        "Dube,Thabo,FR,69001,1.00\n"
        "Weber,Thabo,US,10001,1.00\n"
    )
    assert [r["family_name"] for r in result] == ["Weber", "Dube"]


def test_non_ascii_names_survive(run):
    assert run("Müller,Zoë,DE,01067,1.00\n")[0]["family_name"] == "Müller"


def test_no_data_rows_gives_empty_list(run):
    assert run("") == []


def test_blank_amount_raises(run):
    with pytest.raises(ValueError):
        run("Lee,Amara,FR,31000,\n")
```
