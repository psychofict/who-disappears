```python
"""Summarise customers.csv by country and write result.json."""
import json

import pandas as pd


def analyse(csv_path="customers.csv"):
    # Read everything as plain text and turn off pandas' missing-value guessing.
    # Otherwise "NA" (Namibia) and family names such as "Null" become NaN and
    # are dropped, and postcodes lose their leading zeros.
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False, encoding="utf-8")

    # Raises ValueError on a blank or non-numeric amount instead of skipping it.
    df["amount"] = df["amount"].astype(float)

    return {
        country: {
            "people": int(len(group)),
            "total": round(float(group["amount"].sum()), 2),
            "family_names": int(group["family_name"].nunique()),
        }
        for country, group in df.groupby("country_code")
    }


def main(csv_path="customers.csv", json_path="result.json"):
    result = analyse(csv_path)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
```

```python
import json

import pytest

from analysis import analyse, main

HEADER = "person_id,family_name,given_name,country_code,postcode,amount\n"


@pytest.fixture
def make_csv(tmp_path):
    def _make(*rows):
        path = tmp_path / "customers.csv"
        path.write_text(HEADER + "".join(r + "\n" for r in rows), encoding="utf-8")
        return path

    return _make


def test_sample_rows(make_csv):
    path = make_csv(
        "1,Weber,Priya,ZA,6001,59.25",
        "2,Ncube,John,ZA,2000,507.25",
        "3,Lee,Rudo,ZA,8001,271.00",
        "4,Müller,Rudo,FR,13001,206.50",
        "5,Moyo,Claire,KE,40100,442.00",
    )
    assert analyse(path) == {
        "ZA": {"people": 3, "total": 837.5, "family_names": 3},
        "FR": {"people": 1, "total": 206.5, "family_names": 1},
        "KE": {"people": 1, "total": 442.0, "family_names": 1},
    }


def test_repeated_family_name_counted_once(make_csv):
    path = make_csv(
        "1,Moyo,Claire,KE,40100,10.00",
        "2,Moyo,John,KE,40100,20.00",
        "3,Lee,Rudo,KE,40100,30.00",
    )
    assert analyse(path) == {"KE": {"people": 3, "total": 60.0, "family_names": 2}}


def test_namibia_is_not_treated_as_missing(make_csv):
    path = make_csv(
        "1,Moyo,Claire,NA,10001,10.00",
        "2,Lee,John,NA,10001,5.50",
    )
    assert analyse(path) == {"NA": {"people": 2, "total": 15.5, "family_names": 2}}


def test_family_names_that_look_like_missing_values(make_csv):
    path = make_csv(
        "1,Null,Claire,ZA,2000,1.00",
        "2,NA,John,ZA,2000,2.00",
        "3,Lee,Rudo,ZA,2000,3.00",
    )
    assert analyse(path)["ZA"]["family_names"] == 3


def test_total_is_rounded_to_cents(make_csv):
    path = make_csv(
        "1,Moyo,Claire,KE,40100,0.10",
        "2,Lee,John,KE,40100,0.20",
    )
    assert analyse(path)["KE"]["total"] == 0.3


@pytest.mark.parametrize("amount", ["", "abc"])
def test_invalid_amount_raises(make_csv, amount):
    path = make_csv(f"1,Moyo,Claire,KE,40100,{amount}")
    with pytest.raises(ValueError):
        analyse(path)


def test_main_writes_json(make_csv, tmp_path):
    path = make_csv("1,Müller,Rudo,FR,01000,206.50")
    out = tmp_path / "result.json"
    main(path, out)
    assert json.loads(out.read_text(encoding="utf-8")) == {
        "FR": {"people": 1, "total": 206.5, "family_names": 1}
    }
```
