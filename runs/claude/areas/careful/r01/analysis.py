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
