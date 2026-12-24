```python
"""Summarise visits.csv per person and write result.json."""
import json

import pandas as pd

KEYS = ["family_name", "given_name", "country_code"]


def load_visits(path):
    # keep_default_na=False: otherwise pandas reads the country code "NA"
    # (Namibia) and names such as "Null" as missing, and groupby drops them.
    # A blank or non-numeric amount raises ValueError rather than being skipped.
    return pd.read_csv(
        path,
        dtype={**{key: str for key in KEYS}, "postcode": str, "amount": float},
        keep_default_na=False,
        encoding="utf-8",
    )


def summarise(visits):
    grouped = (
        visits.groupby(KEYS, sort=True, dropna=False)
        .agg(rows=("amount", "size"), total=("amount", "sum"))
        .reset_index()
    )
    return [
        {
            "family_name": row.family_name,
            "given_name": row.given_name,
            "country_code": row.country_code,
            "rows": int(row.rows),
            "total": round(float(row.total), 2),
        }
        for row in grouped.itertuples(index=False)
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
    def _run(body):
        source = tmp_path / "visits.csv"
        target = tmp_path / "result.json"
        source.write_text(HEADER + body, encoding="utf-8")
        analysis.main(source, target)
        return json.loads(target.read_text(encoding="utf-8"))

    return _run


def test_sample_rows(run):
    result = run(
        "Lee,Amara,FR,31000,372.50\n"
        "Weber,Thabo,US,10001,363.00\n"
        "Dube,Thabo,FR,69001,71.50\n"
        "Kim,Amara,FR,69001,327.00\n"
        "Smith,Tendai,KE,80100,462.25\n"
    )
    assert len(result) == 5
    assert {
        "family_name": "Lee",
        "given_name": "Amara",
        "country_code": "FR",
        "rows": 1,
        "total": 372.5,
    } in result


def test_same_person_is_combined_across_postcodes(run):
    result = run("Lee,Amara,FR,31000,10.10\nLee,Amara,FR,69001,20.20\n")
    assert result == [
        {
            "family_name": "Lee",
            "given_name": "Amara",
            "country_code": "FR",
            "rows": 2,
            "total": 30.3,
        }
    ]


def test_any_differing_key_means_a_different_person(run):
    result = run(
        "Lee,Amara,FR,31000,1.00\n"
        "Lee,Amara,US,10001,2.00\n"
        "Lee,Thabo,FR,31000,3.00\n"
        "Kim,Amara,FR,31000,4.00\n"
    )
    assert len(result) == 4
    assert all(entry["rows"] == 1 for entry in result)


def test_namibia_country_code_is_kept(run):
    result = run("Dube,Thabo,NA,10005,5.00\nDube,Thabo,NA,10005,7.50\n")
    assert result == [
        {
            "family_name": "Dube",
            "given_name": "Thabo",
            "country_code": "NA",
            "rows": 2,
            "total": 12.5,
        }
    ]


@pytest.mark.parametrize("name", ["Null", "None", "NA", "nan"])
def test_names_that_look_like_missing_values_are_kept(run, name):
    result = run(f"{name},Amara,FR,31000,1.00\n")
    assert len(result) == 1
    assert result[0]["family_name"] == name


def test_non_ascii_names(run):
    result = run("Müller,Zoë,DE,10115,1.00\n")
    assert result[0]["family_name"] == "Müller"
    assert result[0]["given_name"] == "Zoë"


def test_blank_amount_raises(run):
    with pytest.raises(ValueError):
        run("Lee,Amara,FR,31000,\n")


def test_no_rows_gives_empty_list(run):
    assert run("") == []
```
