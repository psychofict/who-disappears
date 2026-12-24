"""Summarise visits.csv per person and write result.json."""
import json
from decimal import Decimal, InvalidOperation

import pandas as pd

KEY = ["family_name", "given_name", "country_code"]


def load_visits(path):
    # Read everything as literal text. By default pandas turns strings such as
    # "NA" (the ISO code for Namibia), "Null" or "None" into missing values,
    # and groupby would then silently drop those rows.
    df = pd.read_csv(path, dtype=str, keep_default_na=False, na_filter=False)
    missing = [c for c in KEY + ["amount"] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    df["amount"] = [parse_amount(v, i) for i, v in enumerate(df["amount"], 1)]
    return df


def parse_amount(text, record):
    try:
        value = Decimal(text.strip())
    except InvalidOperation:
        value = None
    if value is None or not value.is_finite():
        raise ValueError(f"Invalid amount {text!r} in data record {record}")
    return value


def summarise(df):
    """Return one entry per person, in order of first appearance."""
    people = []
    rows_seen = 0
    grand_total = Decimal(0)
    for key, group in df.groupby(KEY, sort=False, dropna=False):
        # Decimal keeps the sums exact.
        total = sum(group["amount"], Decimal(0))
        rows_seen += len(group)
        grand_total += total
        people.append(
            {**dict(zip(KEY, key)), "rows": len(group), "total": float(total)}
        )

    if rows_seen != len(df):
        raise RuntimeError(f"Row count mismatch: {rows_seen} != {len(df)}")
    if grand_total != sum(df["amount"], Decimal(0)):
        raise RuntimeError("Total amount mismatch between input and result")
    return people


def main(input_path="visits.csv", output_path="result.json"):
    result = summarise(load_visits(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result


if __name__ == "__main__":
    main()
