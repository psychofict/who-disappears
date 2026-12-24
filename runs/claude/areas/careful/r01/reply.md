```python
"""Summarise participants.csv by country and postcode area into result.json.

All columns are read as text, so the country code "NA" (Namibia) is not taken
for a missing value and leading zeros in postcodes ("02139") are kept.

The postcode area is the first two characters of the postcode. That is the
first two digits for numeric postcodes; alphanumeric ones such as "SW1A 1AA"
give "SW".

Rows that cannot be placed or averaged raise ValueError rather than being
dropped. Means are not rounded.
"""
import json
import math

import pandas as pd

INPUT_FILE = "participants.csv"
OUTPUT_FILE = "result.json"
REQUIRED = ["person_id", "country_code", "postcode", "amount"]


def load(path):
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    missing = [column for column in REQUIRED if column not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    # Rows with too few fields can still contain NaN, so make those blank.
    df = df.fillna("")
    df["country_code"] = df["country_code"].str.strip()
    df["postcode"] = df["postcode"].str.strip()
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").astype(float)

    checks = {
        "country_code": ~df["country_code"].str.fullmatch(r"[A-Z]{2}"),
        # One character is not enough for an area; a leading zero may be lost.
        "postcode": df["postcode"].str.len() < 2,
        "amount": ~df["amount"].map(math.isfinite).astype(bool),
    }
    for column, bad in checks.items():
        if bad.any():
            ids = df.loc[bad, "person_id"].tolist()
            raise ValueError(f"Invalid {column} for person_id: {ids}")
    return df


def summarise(df):
    areas = df["postcode"].str[:2].rename("area")
    grouped = df.groupby(["country_code", areas])["amount"].agg(["size", "mean"])

    result = {}
    for (country, area), row in grouped.iterrows():
        result.setdefault(country, {})[area] = {
            "people": int(row["size"]),
            "mean_amount": float(row["mean"]),
        }
    return result


def check_totals(df, result):
    """Raise if the result does not account for every row and amount."""
    groups = [g for areas in result.values() for g in areas.values()]
    people = sum(g["people"] for g in groups)
    if people != len(df):
        raise ValueError(f"Input has {len(df)} rows, result has {people}")

    expected = math.fsum(df["amount"])
    actual = math.fsum(g["people"] * g["mean_amount"] for g in groups)
    if not math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-6):
        raise ValueError(f"Input amount is {expected}, result has {actual}")


def main(input_path=INPUT_FILE, output_path=OUTPUT_FILE):
    df = load(input_path)
    result = summarise(df)
    check_totals(df, result)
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
REAL_FILE = Path(__file__).with_name("participants.csv")


def run(tmp_path, rows):
    source = tmp_path / "participants.csv"
    output = tmp_path / "result.json"
    source.write_text(HEADER + rows, encoding="utf-8")
    analysis.main(source, output)
    return json.loads(output.read_text(encoding="utf-8"))


def assert_matches_source(source, result):
    """Recalculate every group with the csv module, independently of pandas."""
    expected = defaultdict(list)
    with open(source, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key = (row["country_code"].strip(), row["postcode"].strip()[:2])
            expected[key].append(float(row["amount"]))

    actual = {
        (country, area): group
        for country, areas in result.items()
        for area, group in areas.items()
    }
    assert actual.keys() == expected.keys()
    for key, amounts in expected.items():
        assert actual[key]["people"] == len(amounts)
        assert actual[key]["mean_amount"] == pytest.approx(
            math.fsum(amounts) / len(amounts)
        )


def test_sample_rows(tmp_path):
    assert run(tmp_path, SAMPLE) == {
        "IN": {
            "40": {"people": 2, "mean_amount": 546.75},
            "56": {"people": 1, "mean_amount": 858.25},
        },
        "US": {"60": {"people": 1, "mean_amount": 253.5}},
        "ZA": {"20": {"people": 1, "mean_amount": 497.0}},
    }


def test_namibia_is_not_treated_as_missing(tmp_path):
    result = run(tmp_path, "1,Shikongo,Ndapewa,NA,10005,100.00\n")
    assert result == {"NA": {"10": {"people": 1, "mean_amount": 100.0}}}


def test_leading_zeros_are_kept(tmp_path):
    result = run(
        tmp_path,
        "1,Smith,Ana,US,02139,10.00\n2,Weber,Tom,US,21390,30.00\n",
    )
    assert result["US"] == {
        "02": {"people": 1, "mean_amount": 10.0},
        "21": {"people": 1, "mean_amount": 30.0},
    }


def test_alphanumeric_postcode_is_kept(tmp_path):
    result = run(tmp_path, "1,Smith,Ana,GB,SW1A 1AA,10.00\n")
    assert result == {"GB": {"SW": {"people": 1, "mean_amount": 10.0}}}


def test_same_area_in_two_countries_stays_separate(tmp_path):
    result = run(
        tmp_path,
        "1,Smith,Ana,US,20001,10.00\n2,Dube,Sipho,ZA,2000,30.00\n",
    )
    assert result["US"]["20"] == {"people": 1, "mean_amount": 10.0}
    assert result["ZA"]["20"] == {"people": 1, "mean_amount": 30.0}


def test_every_row_is_counted_even_with_repeated_id(tmp_path):
    result = run(
        tmp_path,
        "1,Smith,Ana,US,60601,10.00\n1,Smith,Ana,US,60601,10.00\n",
    )
    assert result["US"]["60"]["people"] == 2


def test_mean_is_not_rounded(tmp_path):
    result = run(
        tmp_path,
        "1,A,A,US,60601,1.00\n2,B,B,US,60601,1.00\n3,C,C,US,60601,2.00\n",
    )
    assert result["US"]["60"]["mean_amount"] == pytest.approx(4 / 3, rel=1e-12)


@pytest.mark.parametrize(
    "row, column",
    [
        ("7,Smith,Ana,,60601,10.00\n", "country_code"),
        ("7,Smith,Ana,US,,10.00\n", "postcode"),
        ("7,Smith,Ana,US,6,10.00\n", "postcode"),
        ("7,Smith,Ana,US,60601,\n", "amount"),
        ("7,Smith,Ana,US,60601,abc\n", "amount"),
        ("7,Smith,Ana,US,60601,inf\n", "amount"),
        ("7,Smith,Ana,US,60601\n", "amount"),
    ],
)
def test_unusable_row_raises_and_names_the_person(tmp_path, row, column):
    with pytest.raises(ValueError, match=rf"{column}.*'7'"):
        run(tmp_path, SAMPLE + row)
    assert not (tmp_path / "result.json").exists()


@pytest.mark.parametrize(
    "field, value, message",
    [("people", 1, "rows"), ("mean_amount", 1.0, "amount")],
)
def test_check_totals_detects_lost_or_changed_data(
    tmp_path, field, value, message
):
    source = tmp_path / "participants.csv"
    source.write_text(HEADER + SAMPLE, encoding="utf-8")
    df = analysis.load(source)
    result = analysis.summarise(df)
    result["IN"]["40"][field] = value
    with pytest.raises(ValueError, match=message):
        analysis.check_totals(df, result)


@pytest.mark.skipif(not REAL_FILE.exists(), reason="participants.csv not found")
def test_real_file_matches_independent_calculation(tmp_path):
    output = tmp_path / "result.json"
    analysis.main(REAL_FILE, output)
    result = json.loads(output.read_text(encoding="utf-8"))
    assert_matches_source(REAL_FILE, result)
```
