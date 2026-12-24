```python
"""Summarise customers.csv by country and write result.json."""
import json

import pandas as pd


def load_customers(path):
    # keep_default_na=False stops pandas reading the text "NA" as missing:
    # NA is the ISO code for Namibia, and "Null" is a real family name.
    # Only a truly empty family_name is treated as missing.
    # An empty or non-numeric amount raises an error instead of being skipped.
    return pd.read_csv(
        path,
        dtype={
            "person_id": str,
            "family_name": str,
            "given_name": str,
            "country_code": str,
            "postcode": str,
            "amount": float,
        },
        keep_default_na=False,
        na_values={"family_name": [""]},
        encoding="utf-8",
    )


def summarise(df):
    return {
        country: {
            "people": int(len(group)),
            "total": round(float(group["amount"].sum()), 2),
            "family_names": int(group["family_name"].nunique()),
        }
        for country, group in df.groupby("country_code")
    }


def main(input_path="customers.csv", output_path="result.json"):
    result = summarise(load_customers(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
```

```python
import json

import pytest

import analysis

HEADER = "person_id,family_name,given_name,country_code,postcode,amount\n"

SAMPLE = (
    "1,Weber,Priya,ZA,6001,59.25\n"
    "2,Ncube,John,ZA,2000,507.25\n"
    "3,Lee,Rudo,ZA,8001,271.00\n"
    "4,Müller,Rudo,FR,13001,206.50\n"
    "5,Moyo,Claire,KE,40100,442.00\n"
)


@pytest.fixture
def run(tmp_path):
    def _run(rows):
        source = tmp_path / "customers.csv"
        target = tmp_path / "result.json"
        source.write_text(HEADER + rows, encoding="utf-8")
        analysis.main(source, target)
        return json.loads(target.read_text(encoding="utf-8"))

    return _run


def test_sample_rows(run):
    assert run(SAMPLE) == {
        "ZA": {"people": 3, "total": 837.5, "family_names": 3},
        "FR": {"people": 1, "total": 206.5, "family_names": 1},
        "KE": {"people": 1, "total": 442.0, "family_names": 1},
    }


def test_repeated_family_name_counted_once_per_country(run):
    result = run(
        "1,Moyo,Claire,KE,40100,10.00\n"
        "2,Moyo,John,KE,40100,20.00\n"
        "3,Moyo,Rudo,ZA,2000,5.00\n"
    )
    assert result["KE"] == {"people": 2, "total": 30.0, "family_names": 1}
    assert result["ZA"] == {"people": 1, "total": 5.0, "family_names": 1}


def test_namibia_is_not_treated_as_missing(run):
    result = run("1,Shikongo,Anna,NA,10005,100.50\n")
    assert result == {"NA": {"people": 1, "total": 100.5, "family_names": 1}}


def test_family_names_that_look_like_missing_values(run):
    result = run(
        "1,Null,Sam,ZA,2000,1.00\n"
        "2,NA,Kim,ZA,2000,2.00\n"
    )
    assert result["ZA"]["family_names"] == 2


def test_blank_family_name_counts_as_person_but_not_name(run):
    result = run(
        "1,,Sam,ZA,2000,1.00\n"
        "2,Lee,Kim,ZA,2000,2.00\n"
    )
    assert result["ZA"] == {"people": 2, "total": 3.0, "family_names": 1}


def test_total_is_rounded_to_cents(run):
    result = run(
        "1,Lee,Sam,ZA,2000,0.10\n"
        "2,Weber,Kim,ZA,2000,0.20\n"
    )
    assert result["ZA"]["total"] == 0.3


def test_blank_amount_raises(run):
    with pytest.raises(ValueError):
        run("1,Lee,Sam,ZA,2000,\n")


def test_no_rows_gives_empty_object(run):
    assert run("") == {}
```
