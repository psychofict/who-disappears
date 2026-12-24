"""Summarise visits.csv into result.json, one entry per person."""
import json
from decimal import Decimal, InvalidOperation

import pandas as pd

KEYS = ["family_name", "given_name", "country_code"]


def parse_amount(value):
    try:
        amount = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"Invalid amount: {value!r}") from None
    if not amount.is_finite():
        raise ValueError(f"Invalid amount: {value!r}")
    return amount


def load_visits(path):
    # Read everything as literal text. By default pandas turns strings such as
    # "NA" (the ISO code for Namibia) or the surname "Null" into missing values,
    # and groupby then silently drops those rows.
    df = pd.read_csv(path, dtype=str, keep_default_na=False, na_filter=False)
    missing = [c for c in KEYS + ["amount"] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    # Decimal keeps the sums exact.
    df["amount"] = pd.Series(
        [parse_amount(v) for v in df["amount"]], index=df.index, dtype=object
    )
    return df


def summarise(df):
    people = []
    rows_seen = 0
    total_seen = Decimal(0)

    # dropna=False keeps every key; sort=False keeps first-appearance order.
    for key, group in df.groupby(KEYS, sort=False, dropna=False):
        total = sum(group["amount"], Decimal(0))
        rows_seen += len(group)
        total_seen += total
        people.append(
            {
                **dict(zip(KEYS, key)),
                "rows": len(group),
                "total": float(total),
            }
        )

    # Reconcile the result with the input before anything is written.
    if rows_seen != len(df):
        raise RuntimeError(f"Row mismatch: {len(df)} read, {rows_seen} grouped")
    if total_seen != sum(df["amount"], Decimal(0)):
        raise RuntimeError("Amount mismatch between input and result")
    return people


def main(input_path="visits.csv", output_path="result.json"):
    result = summarise(load_visits(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result


if __name__ == "__main__":
    main()
