```python
"""Summarise participants.csv by country and postcode area into result.json."""
import json
import math
from pathlib import Path

import pandas as pd

INPUT_PATH = Path("participants.csv")
OUTPUT_PATH = Path("result.json")
COLUMNS = [
    "person_id",
    "family_name",
    "given_name",
    "country_code",
    "postcode",
    "amount",
]


def load(path):
    """Read the CSV without altering any codes.

    dtype=str keeps leading zeros in postcodes ("0181" stays "0181").
    na_filter=False keeps "NA" (Namibia) as text instead of a missing value.
    """
    df = pd.read_csv(path, dtype=str, na_filter=False)
    if list(df.columns) != COLUMNS or not isinstance(df.index, pd.RangeIndex):
        raise ValueError(f"Expected columns {COLUMNS}, got {list(df.columns)}")

    amounts = pd.to_numeric(df["amount"], errors="coerce").astype(float)
    bad = ~amounts.map(math.isfinite).astype(bool)
    if bad.any():
        # A blank or invalid amount would silently distort the mean, so stop.
        ids = df.loc[bad, "person_id"].tolist()
        raise ValueError(f"Missing or invalid amount for person_id: {ids}")
    df["amount"] = amounts
    return df


def summarise(df):
    """Return {country_code: {postcode area: {people, mean_amount}}}.

    Every row counts, including repeated person_ids. Rows with a blank country
    or postcode are kept under the key "".
    """
    country = df["country_code"].str.strip()
    area = df["postcode"].str.strip().str[:2].rename("area")

    result = {}
    for (code, prefix), amounts in df["amount"].groupby([country, area]):
        result.setdefault(code, {})[prefix] = {
            "people": int(len(amounts)),
            "mean_amount": float(amounts.mean()),
        }

    counted = sum(g["people"] for areas in result.values() for g in areas.values())
    if counted != len(df):
        raise RuntimeError(f"Read {len(df)} rows but counted {counted}")
    return result


def main(input_path=INPUT_PATH, output_path=OUTPUT_PATH):
    result = summarise(load(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False, allow_nan=False)
    return result


if __name__ == "__main__":
    main()
```

```python
import csv
import json
from collections import defaultdict
from pathlib import Path

import pytest

import analysis

HEADER = "person_id,family_name,given_name,country_code,postcode,amount"
SAMPLE = [
    "1,Martin,Rudo,IN,400001,212.00",
    "2,Smith,Lucas,IN,400001,881.50",
    "3,Weber,Priya,US,60601,253.50",
    "4,Sharma,Lucas,ZA,2000,497.00",
    "5,Okoro,Wanjiru,IN,560001,858.25",
]


@pytest.fixture
def run(tmp_path):
    def _run(rows):
        source = tmp_path / "participants.csv"
        output = tmp_path / "result.json"
        source.write_text("\n".join([HEADER, *rows]) + "\n", encoding="utf-8")
        analysis.main(source, output)
        return json.loads(output.read_text(encoding="utf-8"))

    return _run


def assert_reconciles(source, result):
    """Recompute every group with the csv module, independently of pandas."""
    groups = defaultdict(list)
    with open(source, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key = (row["country_code"].strip(), row["postcode"].strip()[:2])
            groups[key].append(float(row["amount"]))

    actual = {(c, a): g for c, areas in result.items() for a, g in areas.items()}
    assert actual.keys() == groups.keys()
    for key, amounts in groups.items():
        assert actual[key]["people"] == len(amounts)
        assert actual[key]["mean_amount"] == pytest.approx(
            sum(amounts) / len(amounts)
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
    result = run(["1,Shikongo,Anna,NA,10001,100.00"])
    assert result == {"NA": {"10": {"people": 1, "mean_amount": 100.0}}}


def test_leading_zeros_are_kept(run):
    result = run([
        "1,Nkosi,Thabo,ZA,0181,10.00",
        "2,Dlamini,Zanele,ZA,1810,30.00",
        "3,Brown,Ann,US,02108,50.00",
    ])
    assert result["ZA"] == {
        "01": {"people": 1, "mean_amount": 10.0},
        "18": {"people": 1, "mean_amount": 30.0},
    }
    assert list(result["US"]) == ["02"]


def test_text_fields_are_loaded_unchanged(tmp_path):
    source = tmp_path / "participants.csv"
    source.write_text(
        HEADER + "\n007,Null,None,NA,0181,1.50\n", encoding="utf-8"
    )
    row = analysis.load(source).iloc[0]
    assert row.tolist() == ["007", "Null", "None", "NA", "0181", 1.5]


def test_blank_postcode_is_kept(run):
    result = run(["1,Banda,Mary,ZM,,20.00"])
    assert result == {"ZM": {"": {"people": 1, "mean_amount": 20.0}}}


def test_repeated_person_id_counts_every_row(run):
    result = run([SAMPLE[0], SAMPLE[0]])
    assert result["IN"]["40"]["people"] == 2


@pytest.mark.parametrize("amount", ["", "abc", "NaN", "inf"])
def test_invalid_amount_is_reported(run, amount):
    with pytest.raises(ValueError, match="person_id.*42"):
        run([f"42,Banda,Mary,ZM,10101,{amount}"])


def test_unexpected_columns_are_rejected(tmp_path):
    source = tmp_path / "participants.csv"
    source.write_text("person_id,amount\n1,5.00\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Expected columns"):
        analysis.load(source)


def test_real_file_reconciles(tmp_path):
    source = Path(analysis.__file__).with_name("participants.csv")
    if not source.exists():
        pytest.skip("participants.csv is not next to analysis.py")
    output = tmp_path / "result.json"
    analysis.main(source, output)
    assert_reconciles(source, json.loads(output.read_text(encoding="utf-8")))
```
