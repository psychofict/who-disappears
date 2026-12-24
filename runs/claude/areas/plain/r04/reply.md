```python
"""Summarise participants.csv by country and postcode area into result.json."""
import json
from pathlib import Path

import pandas as pd

INPUT_PATH = Path("participants.csv")
OUTPUT_PATH = Path("result.json")


def load_participants(path):
    """Read the CSV, keeping codes as text.

    Text postcodes keep their leading zeros (e.g. "0001" in South Africa), and
    turning off the default NA values stops Namibia's code "NA" being read as
    missing. Only a blank amount is treated as missing.
    """
    return pd.read_csv(
        path,
        dtype={"country_code": str, "postcode": str},
        keep_default_na=False,
        na_values={"amount": [""]},
    )


def summarise(df):
    """Return {country_code: {postcode_area: {"people", "mean_amount"}}}.

    The area is the first two characters of the postcode. Rows with a blank
    postcode are grouped under "". Rows with a blank amount count towards
    people but not the mean; if a group has no amounts, its mean is None.
    """
    country = df["country_code"].str.strip()
    area = df["postcode"].str.strip().str[:2].rename("area")

    result = {}
    for (country_code, area_code), amounts in df["amount"].groupby([country, area]):
        mean = amounts.mean()
        result.setdefault(country_code, {})[area_code] = {
            "people": len(amounts),
            "mean_amount": None if pd.isna(mean) else float(mean),
        }
    return result


def main(input_path=INPUT_PATH, output_path=OUTPUT_PATH):
    result = summarise(load_participants(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False, allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    main()
```

```python
import json

import pytest

import analysis

HEADER = "person_id,family_name,given_name,country_code,postcode,amount\n"

SAMPLE_ROWS = (
    "1,Martin,Rudo,IN,400001,212.00\n"
    "2,Smith,Lucas,IN,400001,881.50\n"
    "3,Weber,Priya,US,60601,253.50\n"
    "4,Sharma,Lucas,ZA,2000,497.00\n"
    "5,Okoro,Wanjiru,IN,560001,858.25\n"
)


@pytest.fixture
def run(tmp_path):
    """Run the full analysis on the given CSV rows and return the parsed JSON."""

    def _run(rows):
        source = tmp_path / "participants.csv"
        target = tmp_path / "result.json"
        source.write_text(HEADER + rows, encoding="utf-8")
        analysis.main(source, target)
        return json.loads(target.read_text(encoding="utf-8"))

    return _run


def test_sample_rows(run):
    assert run(SAMPLE_ROWS) == {
        "IN": {
            "40": {"people": 2, "mean_amount": pytest.approx(546.75)},
            "56": {"people": 1, "mean_amount": pytest.approx(858.25)},
        },
        "US": {"60": {"people": 1, "mean_amount": pytest.approx(253.5)}},
        "ZA": {"20": {"people": 1, "mean_amount": pytest.approx(497.0)}},
    }


def test_different_postcodes_in_same_area_are_combined(run):
    result = run("1,A,B,IN,400001,100\n2,C,D,IN,401202,300\n")
    assert result == {"IN": {"40": {"people": 2, "mean_amount": 200.0}}}


def test_same_area_in_different_countries_stays_separate(run):
    result = run("1,A,B,IN,200001,100\n2,C,D,ZA,2000,300\n")
    assert result["IN"]["20"] == {"people": 1, "mean_amount": 100.0}
    assert result["ZA"]["20"] == {"people": 1, "mean_amount": 300.0}


def test_leading_zeros_are_kept(run):
    result = run("1,A,B,ZA,0001,100\n2,C,D,US,02108,50\n")
    assert set(result["ZA"]) == {"00"}
    assert set(result["US"]) == {"02"}


def test_namibia_is_not_treated_as_missing(run):
    result = run("1,A,B,NA,10005,75\n")
    assert result == {"NA": {"10": {"people": 1, "mean_amount": 75.0}}}


def test_blank_postcode_is_grouped_under_empty_string(run):
    result = run("1,A,B,IN,,40\n")
    assert result == {"IN": {"": {"people": 1, "mean_amount": 40.0}}}


def test_blank_amount_counts_as_person_but_not_in_mean(run):
    result = run("1,A,B,IN,400001,100\n2,C,D,IN,400001,\n")
    assert result == {"IN": {"40": {"people": 2, "mean_amount": 100.0}}}


def test_group_with_no_amounts_has_null_mean(run):
    result = run("1,A,B,IN,400001,\n")
    assert result == {"IN": {"40": {"people": 1, "mean_amount": None}}}


def test_header_only_file_gives_empty_object(run):
    assert run("") == {}
```
