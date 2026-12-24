```python
"""Summarise participants.csv by country and postcode area into result.json."""
import json

import pandas as pd

INPUT_PATH = "participants.csv"
OUTPUT_PATH = "result.json"


def load_participants(path):
    # Read codes as text so postcodes keep leading zeros, and turn off default
    # NA parsing so that Namibia's country code "NA" is not treated as missing.
    return pd.read_csv(
        path,
        dtype={"country_code": str, "postcode": str, "amount": float},
        keep_default_na=False,
        na_values={"amount": [""]},
    )


def summarise(df):
    # The area is the first two characters of the postcode, so any
    # alphanumeric postcodes (e.g. "SW1A 1AA") are grouped as "SW".
    area = df["postcode"].str.strip().str[:2].rename("area")
    grouped = df.groupby(["country_code", area])["amount"].agg(["size", "mean"])

    result = {}
    for (country, area_code), row in grouped.iterrows():
        mean = row["mean"]
        result.setdefault(country, {})[area_code] = {
            "people": int(row["size"]),
            # Blank amounts are left out of the mean; all blank gives null.
            "mean_amount": None if pd.isna(mean) else float(mean),
        }
    return result


def main(input_path=INPUT_PATH, output_path=OUTPUT_PATH):
    result = summarise(load_participants(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False, allow_nan=False)


if __name__ == "__main__":
    main()
```

```python
import json

import pytest

import analysis

HEADER = "person_id,family_name,given_name,country_code,postcode,amount\n"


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
    result = run(
        "1,Martin,Rudo,IN,400001,212.00\n"
        "2,Smith,Lucas,IN,400001,881.50\n"
        "3,Weber,Priya,US,60601,253.50\n"
        "4,Sharma,Lucas,ZA,2000,497.00\n"
        "5,Okoro,Wanjiru,IN,560001,858.25\n"
    )
    assert result == {
        "IN": {
            "40": {"people": 2, "mean_amount": pytest.approx(546.75)},
            "56": {"people": 1, "mean_amount": pytest.approx(858.25)},
        },
        "US": {"60": {"people": 1, "mean_amount": pytest.approx(253.5)}},
        "ZA": {"20": {"people": 1, "mean_amount": pytest.approx(497.0)}},
    }


def test_different_postcodes_in_same_area_are_combined(run):
    result = run("1,A,B,IN,400001,10\n2,C,D,IN,400099,20\n")
    assert result == {
        "IN": {"40": {"people": 2, "mean_amount": pytest.approx(15)}}
    }


def test_same_area_in_different_countries_stays_separate(run):
    result = run("1,A,B,IN,200001,10\n2,C,D,ZA,2000,30\n")
    assert result["IN"]["20"] == {"people": 1, "mean_amount": 10}
    assert result["ZA"]["20"] == {"people": 1, "mean_amount": 30}


def test_leading_zeros_are_kept(run):
    result = run("1,A,B,US,02139,10\n2,C,D,ZA,0001,20\n")
    assert set(result["US"]) == {"02"}
    assert set(result["ZA"]) == {"00"}


def test_namibia_is_not_treated_as_missing(run):
    result = run("1,A,B,NA,10001,40\n")
    assert result == {"NA": {"10": {"people": 1, "mean_amount": 40}}}


def test_blank_amount_counts_as_person_but_not_in_mean(run):
    result = run("1,A,B,IN,400001,10\n2,C,D,IN,400001,\n")
    assert result["IN"]["40"] == {"people": 2, "mean_amount": 10}


def test_all_blank_amounts_give_null_mean(run):
    result = run("1,A,B,IN,400001,\n")
    assert result["IN"]["40"] == {"people": 1, "mean_amount": None}
```
