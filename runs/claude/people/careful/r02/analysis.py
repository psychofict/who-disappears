"""Summarise visits.csv per person and write result.json."""
import json
from decimal import Decimal, InvalidOperation

import pandas as pd

KEYS = ["family_name", "given_name", "country_code"]


def parse_amount(value):
    """Convert to an exact Decimal; reject blank or invalid amounts."""
    try:
        amount = Decimal(str(value).strip())
    except InvalidOperation:
        raise ValueError(f"Invalid amount: {value!r}") from None
    if not amount.is_finite():
        raise ValueError(f"Invalid amount: {value!r}")
    return amount


def load_visits(path):
    # Read everything as text and turn off missing-value detection. Otherwise
    # pandas reads "NA" (Namibia), or a name such as "Null", as missing, and
    # groupby then drops those rows. It also keeps leading zeros in postcodes.
    df = pd.read_csv(
        path, dtype=str, keep_default_na=False, na_filter=False,
        encoding="utf-8-sig",
    )
    missing = [c for c in KEYS + ["amount"] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    amounts = [parse_amount(v) for v in df["amount"]]
    df["amount"] = pd.Series(amounts, index=df.index, dtype=object)
    return df


def summarise(df):
    """Return one entry per person, in order of first appearance."""
    result = []
    grand_total = Decimal(0)
    for key, group in df.groupby(KEYS, sort=False, dropna=False):
        total = sum(group["amount"], Decimal(0))
        grand_total += total
        result.append({
            **dict(zip(KEYS, key)),
            "rows": len(group),
            "total": float(total),
        })

    # Reconcile the result with the input before anything is written.
    if sum(entry["rows"] for entry in result) != len(df):
        raise RuntimeError("Row count mismatch between input and result")
    if grand_total != sum(df["amount"], Decimal(0)):
        raise RuntimeError("Amount mismatch between input and result")
    return result


def main(input_path="visits.csv", output_path="result.json"):
    result = summarise(load_visits(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result


if __name__ == "__main__":
    main()
