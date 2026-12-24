"""Summarise visits.csv per person and write result.json."""
import json
from decimal import Decimal, InvalidOperation

import pandas as pd

KEYS = ["family_name", "given_name", "country_code"]
REQUIRED = KEYS + ["amount"]


def load_visits(path):
    # Read everything as literal text. By default pandas turns strings such as
    # "NA" (the ISO code for Namibia), "Null" or "None" into missing values,
    # and groupby then silently drops those rows.
    df = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        na_filter=False,
        encoding="utf-8-sig",
    )
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    return df


def parse_amount(text):
    try:
        value = Decimal(text.strip())
    except (InvalidOperation, AttributeError):
        raise ValueError(f"Invalid amount: {text!r}") from None
    if not value.is_finite():
        raise ValueError(f"Invalid amount: {text!r}")
    return value


def summarise(df):
    # Decimal keeps the sums exact; convert to float only for the JSON output.
    amounts = [parse_amount(a) for a in df["amount"]]
    data = df[KEYS].copy()
    data["amount"] = pd.Series(amounts, index=df.index, dtype=object)

    result = []
    grand_total = Decimal(0)
    for key, group in data.groupby(KEYS, sort=False, dropna=False):
        total = sum(group["amount"], Decimal(0))
        grand_total += total
        result.append(
            {
                "family_name": key[0],
                "given_name": key[1],
                "country_code": key[2],
                "rows": len(group),
                "total": float(total),
            }
        )

    # Reconcile the result with the input.
    if sum(r["rows"] for r in result) != len(df):
        raise RuntimeError("Row count mismatch between input and result")
    if grand_total != sum(amounts, Decimal(0)):
        raise RuntimeError("Amount mismatch between input and result")
    return result


def main(input_path="visits.csv", output_path="result.json"):
    result = summarise(load_visits(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result


if __name__ == "__main__":
    main()
