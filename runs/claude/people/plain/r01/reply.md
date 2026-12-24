```python
"""Summarise visits.csv into one entry per person and write result.json."""
import json

import pandas as pd

PERSON = ["family_name", "given_name", "country_code"]


def summarise(csv_path):
    # keep_default_na=False stops pandas reading real text such as country code
    # "NA" (Namibia) or the surname "Null" as missing, which would make groupby
    # drop those people. A blank or non-numeric amount raises an error.
    visits = pd.read_csv(
        csv_path,
        dtype={**{col: str for col in PERSON}, "postcode": str, "amount": float},
        keep_default_na=False,
        encoding="utf-8",
    )
    grouped = visits.groupby(PERSON, sort=False, as_index=False).agg(
        rows=("amount", "size"),
        total=("amount", "sum"),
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


def main(csv_path="visits.csv", json_path="result.json"):
    result = summarise(csv_path)
    with open(json_path, "w", encoding="utf-8") as f:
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
        src = tmp_path / "visits.csv"
        dst = tmp_path / "result.json"
        src.write_text(HEADER + body, encoding="utf-8")
        analysis.main(src, dst)
        return json.loads(dst.read_text(encoding="utf-8"))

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
        "Kim,Amara,FR,69001,327.00\n"
        "Lee,Amara,FR,69001,10.25\n"
    )
    assert [(p["family_name"], p["rows"], p["total"]) for p in result] == [
        ("Lee", 2, 382.75),
        ("Kim", 1, 327.0),
    ]


def test_each_part_of_the_key_separates_people(run):
    result = run(
        "Dube,Thabo,FR,69001,1.00\n"
        "Dube,Thabo,US,10001,2.00\n"
        "Dube,Amara,FR,69001,3.00\n"
        "Weber,Thabo,FR,69001,4.00\n"
    )
    assert len(result) == 4
    assert all(p["rows"] == 1 for p in result)


def test_namibia_country_code_is_kept(run):
    result = run(
        "Dube,Tendai,NA,10001,20.00\n"
        "Dube,Tendai,NA,10001,5.50\n"
    )
    assert result == [
        {
            "family_name": "Dube",
            "given_name": "Tendai",
            "country_code": "NA",
            "rows": 2,
            "total": 25.5,
        }
    ]


@pytest.mark.parametrize("name", ["Null", "NA", "None", "nan"])
def test_names_that_look_like_missing_values_are_kept(run, name):
    result = run(f"{name},Amara,KE,80100,5.00\n")
    assert len(result) == 1
    assert result[0]["family_name"] == name


def test_blank_postcode_does_not_drop_row(run):
    result = run("Smith,Tendai,KE,,462.25\n")
    assert result[0]["rows"] == 1
    assert result[0]["total"] == 462.25


def test_total_is_rounded_to_cents(run):
    result = run("Lee,Amara,FR,31000,0.10\nLee,Amara,FR,31000,0.20\n")
    assert result[0]["total"] == 0.3


def test_non_ascii_names_survive(run):
    result = run("Müller,Zoë,DE,10115,12.00\n")
    assert (result[0]["family_name"], result[0]["given_name"]) == ("Müller", "Zoë")


def test_blank_amount_raises(run):
    with pytest.raises(ValueError):
        run("Lee,Amara,FR,31000,\n")


def test_header_only_file_gives_empty_list(run):
    assert run("") == []
```
