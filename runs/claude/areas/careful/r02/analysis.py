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
