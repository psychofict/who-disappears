```python
"""Summarise participants.csv by country and postcode area into result.json.

Every column is read as text, with pandas' missing-value detection turned off:
  * country_code "NA" (Namibia) would otherwise become NaN and be dropped
  * postcodes such as "0181" would otherwise lose their leading zeros

The postcode area is the first two characters of the postcode, so alphanumeric
postcodes also work. Rows with a blank country or postcode are kept under the
key "". A blank or invalid amount stops the run with an error, because skipping
it would silently change the result.
"""
import json
import math

import numpy as np
import pandas as pd

INPUT_FILE = "participants.csv"
OUTPUT_FILE = "result.json"
REQUIRED_COLUMNS = ["person_id", "country_code", "postcode", "amount"]


def load_participants(path):
    df = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        na_filter=False,
        encoding="utf-8-sig",
    )

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    amounts = pd.to_numeric(df["amount"], errors="coerce").astype(float)
    bad = ~np.isfinite(amounts)
    if bad.any():
        ids = df.loc[bad, "person_id"].tolist()
        raise ValueError(f"Blank or invalid amount for person_id: {ids}")

    df["amount"] = amounts
    df["country_code"] = df["country_code"].str.strip()
    df["postcode"] = df["postcode"].str.strip()
    return df


def summarise(df):
    areas = df["postcode"].str[:2].rename("area")
    grouped = df.groupby(["country_code", areas], dropna=False)["amount"]

    result = {}
    for (country, area), amounts in grouped:
        result.setdefault(country, {})[area] = {
            "people": int(len(amounts)),
            "mean_amount": float(amounts.mean()),
        }

    check_totals(df, result)
    return result


def check_totals(df, result):
    """Raise if the result does not account for every row and amount."""
    groups = [g for areas in result.values() for g in areas.values()]

    people = sum(g["people"] for g in groups)
    if people != len(df):
        raise RuntimeError(f"Row count mismatch: {len(df)} in, {people} out")

    total_in = math.fsum(df["amount"])
    total_out = math.fsum(g["people"] * g["mean_amount"] for g in groups)
    if not math.isclose(total_in, total_out, rel_tol=1e-9, abs_tol=1e-6):
        raise RuntimeError(f"Amount mismatch: {total_in} in, {total_out} out")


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


def test_sample_rows(run):
    assert run(SAMPLE) == {
        "IN": {
            "40": {"people": 2, "mean_amount": pytest.approx(546.75)},
            "56": {"people": 1, "mean_amount": pytest.approx(858.25)},
        },
        "US": {"60": {"people": 1, "mean_amount": pytest.approx(253.5)}},
        "ZA": {"20": {"people": 1, "mean_amount": pytest.approx(497.0)}},
    }


def test_namibia_is_not_treated_as_missing(run):
    result = run(SAMPLE + "6,Shikongo,Ndapewa,NA,10005,100.00\n")
    assert result["NA"] == {"10": {"people": 1, "mean_amount": 100.0}}


def test_leading_zeros_are_kept(run):
    result = run(
        "1,Dlamini,Thabo,ZA,0181,10.00\n"
        "2,Jones,Ann,US,02108,20.00\n"
        "3,Naidoo,Priya,ZA,1810,30.00\n"
    )
    assert set(result["ZA"]) == {"01", "18"}
    assert set(result["US"]) == {"02"}


def test_same_area_in_different_countries_stays_separate(run):
    result = run("1,A,B,US,20001,10.00\n2,C,D,ZA,2000,30.00\n")
    assert result["US"]["20"] == {"people": 1, "mean_amount": 10.0}
    assert result["ZA"]["20"] == {"people": 1, "mean_amount": 30.0}


def test_blank_country_and_postcode_are_kept(run):
    result = run("1,A,B,,10001,5.00\n2,C,D,US,,7.00\n")
    assert result[""]["10"]["people"] == 1
    assert result["US"][""]["people"] == 1


def test_names_that_look_missing_do_not_affect_counts(run):
    result = run("1,Null,None,IN,400001,10.00\n2,NA,nan,IN,400001,20.00\n")
    assert result == {"IN": {"40": {"people": 2, "mean_amount": 15.0}}}


def test_repeated_rows_are_all_counted(run):
    row = "1,Martin,Rudo,IN,400001,212.00\n"
    assert run(row + row)["IN"]["40"]["people"] == 2


def test_mean_is_not_rounded(run):
    result = run(
        "1,A,B,IN,400001,1.00\n"
        "2,C,D,IN,400001,1.00\n"
        "3,E,F,IN,400001,2.00\n"
    )
    assert result["IN"]["40"]["mean_amount"] == pytest.approx(4 / 3, rel=1e-12)


@pytest.mark.parametrize("amount", ["", "abc", "nan", "inf"])
def test_bad_amount_raises_and_names_the_person(run, amount):
    with pytest.raises(ValueError, match="42"):
        run(f"42,A,B,IN,400001,{amount}\n")


def test_check_totals_detects_a_lost_group(tmp_path):
    source = tmp_path / "participants.csv"
    source.write_text(HEADER + SAMPLE, encoding="utf-8")
    df = analysis.load_participants(source)
    result = analysis.summarise(df)
    del result["ZA"]
    with pytest.raises(RuntimeError, match="Row count mismatch"):
        analysis.check_totals(df, result)


def test_real_file_reconciles_with_independent_read(tmp_path):
    source = Path(analysis.__file__).with_name("participants.csv")
    if not source.exists():
        pytest.skip("participants.csv is not next to analysis.py")

    # Recompute with the csv module so pandas' parsing is checked independently.
    expected = {}
    with source.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key = (row["country_code"].strip(), row["postcode"].strip()[:2])
            expected.setdefault(key, []).append(float(row["amount"]))

    target = tmp_path / "result.json"
    analysis.main(source, target)
    result = json.loads(target.read_text(encoding="utf-8"))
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
```
