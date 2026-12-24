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
