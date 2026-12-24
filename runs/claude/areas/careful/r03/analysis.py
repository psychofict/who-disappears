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
