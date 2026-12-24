```python
"""Summarise visits.csv per person and write result.json."""
import json

import pandas as pd

PERSON = ["family_name", "given_name", "country_code"]


def load_visits(path):
    # keep_default_na=False stops pandas from turning real text into missing
    # values: "NA" is the ISO code for Namibia, and "Null" is a real surname.
    # Only a blank amount is treated as missing.
    # Reading postcode as text preserves leading zeros.
    return pd.read_csv(
        path,
        dtype={
            "family_name": str,
            "given_name": str,
            "country_code": str,
            "postcode": str,
            "amount": float,
        },
        keep_default_na=False,
        na_values={"amount": [""]},
    )


def summarise(visits):
    """Return one dict per person, in order of first appearance."""
    grouped = visits.groupby(PERSON, sort=False, dropna=False)["amount"]
    summary = grouped.agg(rows="size", total="sum").reset_index()
    return [
        {
            "family_name": row.family_name,
            "given_name": row.given_name,
            "country_code": row.country_code,
            "rows": int(row.rows),
            "total": round(float(row.total), 2),
        }
        for row in summary.itertuples(index=False)
    ]


def main(input_path="visits.csv", output_path="result.json"):
    result = summarise(load_visits(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
```

```python
import json

import pytest

import analysis

HEADER = "family_name,given_name,country_code,postcode,amount\n"


@pytest.fixture
def run(tmp_path):
    def _run(rows):
        source = tmp_path / "visits.csv"
        target = tmp_path / "result.json"
        source.write_text(HEADER + rows, encoding="utf-8")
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
    result = run(
        "Lee,Amara,FR,31000,372.50\n"
        "Weber,Thabo,US,10001,363.00\n"
        "Lee,Amara,FR,69001,27.25\n"
    )
    assert len(result) == 2
    assert result[0]["family_name"] == "Lee"
    assert result[0]["rows"] == 2
    assert result[0]["total"] == pytest.approx(399.75)


def test_different_name_or_country_is_a_different_person(run):
    result = run(
        "Lee,Amara,FR,31000,10.00\n"
        "Lee,Amara,US,10001,20.00\n"
        "Lee,Thabo,FR,31000,30.00\n"
        "Kim,Amara,FR,31000,40.00\n"
    )
    assert [r["total"] for r in result] == [10.0, 20.0, 30.0, 40.0]
    assert all(r["rows"] == 1 for r in result)


def test_namibia_country_code_is_kept(run):
    result = run(
        "Dube,Tendai,NA,10005,50.00\n"
        "Dube,Tendai,NA,10005,25.50\n"
    )
    assert result == [
        {
            "family_name": "Dube",
            "given_name": "Tendai",
            "country_code": "NA",
            "rows": 2,
            "total": 75.5,
        }
    ]


def test_names_that_look_like_missing_values_are_kept(run):
    result = run("Null,None,KE,80100,12.00\n")
    assert result[0]["family_name"] == "Null"
    assert result[0]["given_name"] == "None"


def test_blank_amount_counts_as_a_row_but_adds_nothing(run):
    result = run(
        "Smith,Tendai,KE,80100,462.25\n"
        "Smith,Tendai,KE,80100,\n"
    )
    assert result[0]["rows"] == 2
    assert result[0]["total"] == pytest.approx(462.25)


def test_total_is_rounded_to_cents(run):
    result = run(
        "Kim,Amara,FR,69001,0.10\n"
        "Kim,Amara,FR,69001,0.20\n"
    )
    assert result[0]["total"] == 0.3


def test_postcode_leading_zeros_are_preserved(tmp_path):
    source = tmp_path / "visits.csv"
    source.write_text(HEADER + "Kim,Amara,FR,01000,5.00\n", encoding="utf-8")
    assert analysis.load_visits(source)["postcode"].tolist() == ["01000"]


def test_header_only_file_gives_empty_list(run):
    assert run("") == []
```
