```python
"""Summarise participants.csv by country and postcode area into result.json.

Everything is read as text, because pandas' defaults would alter records:
  - "NA" (Namibia) would become a missing value and be dropped by groupby
  - postcodes such as "0181" would lose their leading zeros

Rows with a blank country or postcode are kept under the key "".
A blank or non-numeric amount raises an error rather than being skipped.
For alphanumeric postcodes, the area is the first two characters.
"""
import json

import numpy as np
import pandas as pd

INPUT_FILE = "participants.csv"
OUTPUT_FILE = "result.json"


def load_participants(path):
    df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")

    amounts = pd.to_numeric(df["amount"], errors="coerce").astype(float)
    bad = ~np.isfinite(amounts)
    if bad.any():
        ids = df.loc[bad, "person_id"].tolist()
        raise ValueError(f"Missing or invalid amount for person_id: {ids}")

    df["amount"] = amounts
    return df


def summarise(df):
    areas = df["postcode"].str.strip().str[:2].rename("area")
    grouped = df.groupby(["country_code", areas], dropna=False)["amount"]

    result = {}
    for (country, area), amounts in grouped:
        result.setdefault(country, {})[area] = {
            "people": int(len(amounts)),
            "mean_amount": float(amounts.mean()),
        }

    counted = sum(g["people"] for c in result.values() for g in c.values())
    if counted != len(df):
        raise RuntimeError(f"Read {len(df)} rows but summarised {counted}")
    return result


def main(input_path=INPUT_FILE, output_path=OUTPUT_FILE):
    result = summarise(load_participants(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False, allow_nan=False)
    return result


if __name__ == "__main__":
    main()
```

```python
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import pytest

import analysis

HEADER = "person_id,family_name,given_name,country_code,postcode,amount\n"
SAMPLE = (
    "1,Martin,Rudo,IN,400001,212.00\n"
    "2,Smith,Lucas,IN,400001,881.50\n"
    "3,Weber,Priya,US,60601,253.50\n"
    "4,Sharma,Lucas,ZA,2000,497.00\n"
    "5,Okoro,Wanjiru,IN,560001,858.25\n"
)


@pytest.fixture
def run(tmp_path):
    def _run(rows):
        source = tmp_path / "participants.csv"
        target = tmp_path / "result.json"
        source.write_text(HEADER + rows, encoding="utf-8")
        analysis.main(source, target)
        return json.loads(target.read_text(encoding="utf-8"))

    return _run


def assert_reconciles(source, result):
    """Recalculate every group without pandas and compare with the result."""
    expected = defaultdict(list)
    with open(source, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key = (row["country_code"], row["postcode"].strip()[:2])
            expected[key].append(float(row["amount"]))

    actual = {(c, a): g for c, areas in result.items() for a, g in areas.items()}
    assert actual.keys() == expected.keys()
    for key, amounts in expected.items():
        assert actual[key]["people"] == len(amounts)
        assert actual[key]["mean_amount"] == pytest.approx(
            math.fsum(amounts) / len(amounts)
        )


def test_sample_rows(run):
    assert run(SAMPLE) == {
        "IN": {
            "40": {"people": 2, "mean_amount": 546.75},
            "56": {"people": 1, "mean_amount": 858.25},
        },
        "US": {"60": {"people": 1, "mean_amount": 253.5}},
        "ZA": {"20": {"people": 1, "mean_amount": 497.0}},
    }


def test_namibia_is_not_treated_as_missing(run):
    assert run("1,Shikongo,Ndapewa,NA,10001,100.00\n") == {
        "NA": {"10": {"people": 1, "mean_amount": 100.0}}
    }


def test_leading_zeros_are_kept(run):
    result = run("1,A,B,ZA,0181,10.00\n2,C,D,US,02139,20.00\n")
    assert set(result["ZA"]) == {"01"}
    assert set(result["US"]) == {"02"}


def test_blank_country_and_postcode_are_kept(run):
    result = run("1,A,B,ZA,,10.00\n2,C,D,,2000,20.00\n")
    assert result["ZA"][""] == {"people": 1, "mean_amount": 10.0}
    assert result[""]["20"] == {"people": 1, "mean_amount": 20.0}


def test_same_area_in_different_countries_stays_separate(run):
    result = run("1,A,B,IN,200001,10.00\n2,C,D,ZA,2000,30.00\n")
    assert result["IN"]["20"]["mean_amount"] == 10.0
    assert result["ZA"]["20"]["mean_amount"] == 30.0


def test_repeated_rows_are_all_counted(run):
    row = "1,A,B,ZA,2000,10.00\n"
    assert run(row + row)["ZA"]["20"]["people"] == 2


def test_names_that_look_like_missing_values_are_unchanged(tmp_path):
    source = tmp_path / "participants.csv"
    source.write_text(HEADER + "001,Null,None,ZA,2000,10.00\n", encoding="utf-8")
    row = analysis.load_participants(source).iloc[0]
    assert (row["person_id"], row["family_name"], row["given_name"]) == (
        "001",
        "Null",
        "None",
    )


@pytest.mark.parametrize("amount", ["", "abc", "nan", "inf"])
def test_invalid_amount_raises_and_names_the_record(run, amount):
    with pytest.raises(ValueError, match="77"):
        run(f"77,A,B,ZA,2000,{amount}\n")


def test_mixed_file_reconciles(run, tmp_path):
    result = run(
        SAMPLE
        + "6,A,B,NA,10001,0.10\n"
        + "7,C,D,NA,10005,0.20\n"
        + "8,E,F,ZA,0181,-5.00\n"
        + "9,G,H,US,,7.77\n"
    )
    assert_reconciles(tmp_path / "participants.csv", result)


def test_real_file_reconciles(tmp_path):
    source = Path(analysis.__file__).with_name("participants.csv")
    if not source.exists():
        pytest.skip("participants.csv is not next to analysis.py")
    target = tmp_path / "result.json"
    analysis.main(source, target)
    assert_reconciles(source, json.loads(target.read_text(encoding="utf-8")))
```
