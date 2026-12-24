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
