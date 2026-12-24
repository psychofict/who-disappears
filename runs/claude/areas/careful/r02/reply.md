```python
"""Summarise participants.csv by country and postcode area into result.json.

Handling of awkward data:
- Everything is read as text, so postcodes keep leading zeros ("0181" -> "01")
  and the country code "NA" (Namibia) is not mistaken for a missing value.
- The postcode area is the first two characters of the postcode.
- Rows with a blank postcode are kept, under the area "unknown".
- A blank country code, or a blank or non-numeric amount, raises an error
  rather than silently dropping or altering a record.
- Means are not rounded.
"""
import json

import numpy as np
import pandas as pd

INPUT_FILE = "participants.csv"
OUTPUT_FILE = "result.json"
UNKNOWN_AREA = "unknown"


def load_participants(path):
    df = pd.read_csv(path, dtype=str, keep_default_na=False).fillna("")

    df["country_code"] = df["country_code"].str.strip()
    df["postcode"] = df["postcode"].str.strip()

    blank_country = df["country_code"] == ""
    if blank_country.any():
        ids = df.loc[blank_country, "person_id"].tolist()
        raise ValueError(f"Missing country_code for person_id: {ids}")

    amounts = pd.to_numeric(df["amount"], errors="coerce").astype(float)
    bad_amount = ~np.isfinite(amounts)
    if bad_amount.any():
        ids = df.loc[bad_amount, "person_id"].tolist()
        raise ValueError(f"Missing or invalid amount for person_id: {ids}")
    df["amount"] = amounts

    return df


def summarise(df):
    area = df["postcode"].str[:2].replace("", UNKNOWN_AREA).rename("area")
    grouped = df.groupby(["country_code", area], dropna=False)["amount"].agg(
        ["size", "mean"]
    )

    result = {}
    for (country, area_code), row in grouped.iterrows():
        result.setdefault(country, {})[area_code] = {
            "people": int(row["size"]),
            "mean_amount": float(row["mean"]),
        }

    check_totals(df, result)
    return result


def check_totals(df, result):
    """Confirm the result accounts for every input row and the full amount."""
    groups = [g for areas in result.values() for g in areas.values()]
    people = sum(g["people"] for g in groups)
    if people != len(df):
        raise RuntimeError(f"Read {len(df)} rows but result contains {people}")

    total = sum(g["people"] * g["mean_amount"] for g in groups)
    if not np.isclose(total, df["amount"].sum(), rtol=1e-9, atol=1e-6):
        raise RuntimeError("Total amount in the result does not match the input")


def main(input_path=INPUT_FILE, output_path=OUTPUT_FILE):
    result = summarise(load_participants(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False, allow_nan=False)
    return result


if __name__ == "__main__":
    main()
```

```python
import json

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
        output = tmp_path / "result.json"
        source.write_text(HEADER + rows, encoding="utf-8")
        analysis.main(source, output)
        return json.loads(output.read_text(encoding="utf-8"))

    return _run


def count_people(result):
    return sum(g["people"] for areas in result.values() for g in areas.values())


def test_sample_rows(run):
    assert run(SAMPLE) == {
        "IN": {
            "40": {"people": 2, "mean_amount": pytest.approx(546.75)},
            "56": {"people": 1, "mean_amount": pytest.approx(858.25)},
        },
        "US": {"60": {"people": 1, "mean_amount": pytest.approx(253.50)}},
        "ZA": {"20": {"people": 1, "mean_amount": pytest.approx(497.00)}},
    }


def test_namibia_is_not_treated_as_missing(run):
    result = run(SAMPLE + "6,Nangolo,Anna,NA,10005,100.00\n")
    assert result["NA"] == {"10": {"people": 1, "mean_amount": 100.0}}
    assert count_people(result) == 6


def test_leading_zeros_are_kept(run):
    result = run(
        "1,Dube,Sam,ZA,0181,10.00\n"
        "2,Jones,Kim,US,02134,20.00\n"
        "3,Ndlovu,Thandi,ZA,1810,30.00\n"
    )
    assert set(result["ZA"]) == {"01", "18"}
    assert set(result["US"]) == {"02"}


def test_blank_postcode_is_kept_and_does_not_affect_others(run):
    result = run(SAMPLE + "6,Moyo,Tariro,ZW,,75.00\n")
    assert result["ZW"] == {"unknown": {"people": 1, "mean_amount": 75.0}}
    assert set(result["IN"]) == {"40", "56"}
    assert count_people(result) == 6


def test_same_area_in_different_countries_stays_separate(run):
    result = run("1,A,B,IN,400001,10.00\n2,C,D,US,40202,30.00\n")
    assert result["IN"]["40"] == {"people": 1, "mean_amount": 10.0}
    assert result["US"]["40"] == {"people": 1, "mean_amount": 30.0}


def test_every_row_counts_even_if_repeated(run):
    row = "1,Martin,Rudo,IN,400001,212.00\n"
    assert run(row + row)["IN"]["40"]["people"] == 2


def test_names_that_look_like_missing_values_are_kept(run):
    result = run("1,Null,None,IN,400001,10.00\n2,NA,nan,IN,400001,20.00\n")
    assert result == {"IN": {"40": {"people": 2, "mean_amount": 15.0}}}


def test_mean_is_not_rounded(run):
    result = run(
        "1,A,B,IN,400001,1.00\n2,C,D,IN,400001,1.00\n3,E,F,IN,400001,2.00\n"
    )
    assert result["IN"]["40"]["mean_amount"] == pytest.approx(4 / 3, abs=1e-12)


@pytest.mark.parametrize("amount", ["", "abc", "nan", "inf"])
def test_invalid_amount_raises(run, amount):
    with pytest.raises(ValueError, match="amount"):
        run(SAMPLE + f"6,A,B,IN,400001,{amount}\n")


def test_missing_country_raises(run):
    with pytest.raises(ValueError, match="country_code"):
        run(SAMPLE + "6,A,B,,400001,10.00\n")


def test_check_totals_detects_a_lost_group(tmp_path):
    source = tmp_path / "participants.csv"
    source.write_text(HEADER + SAMPLE, encoding="utf-8")
    df = analysis.load_participants(source)
    result = analysis.summarise(df)
    del result["ZA"]
    with pytest.raises(RuntimeError):
        analysis.check_totals(df, result)
```
