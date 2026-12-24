"""Summarise customers.csv by country and write result.json."""
import json
from decimal import Decimal, InvalidOperation

import pandas as pd

INPUT_FILE = "customers.csv"
OUTPUT_FILE = "result.json"
REQUIRED = ["country_code", "family_name", "amount"]


def load_customers(path):
    # Read everything as text and turn off missing-value detection. Otherwise
    # pandas turns the country code "NA" (Namibia) and family names such as
    # "Null" or "NA" into missing values, and strips leading zeros in postcodes.
    return pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        na_filter=False,
        encoding="utf-8-sig",
    )


def parse_amount(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        raise ValueError(f"Invalid amount: {text!r}") from None
    if not value.is_finite():
        raise ValueError(f"Invalid amount: {text!r}")
    return value


def summarise(df):
    missing = [column for column in REQUIRED if column not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    # Stop on incomplete records instead of silently dropping them.
    for column in REQUIRED:
        blank = df[column].str.strip() == ""
        if blank.any():
            raise ValueError(f"{int(blank.sum())} row(s) have a blank {column}")

    # Decimal keeps sums exact; convert to float only for the JSON output.
    amounts = df["amount"].map(parse_amount)
    data = df.assign(amount=amounts)

    result = {}
    grand_total = Decimal(0)
    for code, group in data.groupby("country_code", dropna=False):
        total = sum(group["amount"], Decimal(0))
        grand_total += total
        result[code] = {
            "people": len(group),
            "total": float(total),
            "family_names": int(group["family_name"].nunique(dropna=False)),
        }

    # Reconcile the result with the input.
    if sum(entry["people"] for entry in result.values()) != len(df):
        raise RuntimeError("Row count in result does not match the input")
    if grand_total != sum(amounts, Decimal(0)):
        raise RuntimeError("Total amount in result does not match the input")

    return result


def main(input_path=INPUT_FILE, output_path=OUTPUT_FILE):
    result = summarise(load_customers(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return result


if __name__ == "__main__":
    main()
