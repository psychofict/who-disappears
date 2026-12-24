"""Summarise visits.csv per person and write result.json."""
import json
from decimal import Decimal, InvalidOperation

import pandas as pd

KEYS = ["family_name", "given_name", "country_code"]


def parse_amount(text):
    """Convert to Decimal so sums are exact; reject missing or invalid amounts."""
    try:
        value = Decimal(text)
    except InvalidOperation:
        raise ValueError(f"Invalid amount: {text!r}") from None
    if not value.is_finite():
        raise ValueError(f"Invalid amount: {text!r}")
    return value


def load_visits(path):
    # Read everything as text and turn off NA detection. Otherwise pandas reads
    # "NA" (Namibia) and names such as "Null" as missing, and groupby drops them.
    return pd.read_csv(
        path, dtype=str, keep_default_na=False, na_filter=False, encoding="utf-8-sig"
    )


def summarise(df):
    amounts = [parse_amount(text) for text in df["amount"]]
    data = df[KEYS].copy()
    data["amount"] = pd.Series(amounts, index=df.index, dtype=object)

    result = []
    total_rows = 0
    grand_total = Decimal(0)
    for key, group in data.groupby(KEYS, sort=False, dropna=False):
        total = sum(group["amount"], Decimal(0))
        total_rows += len(group)
        grand_total += total
        result.append({**dict(zip(KEYS, key)), "rows": len(group), "total": float(total)})

    # Reconcile the groups with the input before anything is written.
    if total_rows != len(df):
        raise RuntimeError(f"Row count mismatch: {len(df)} in, {total_rows} out")
    if grand_total != sum(amounts, Decimal(0)):
        raise RuntimeError("Amount total mismatch between input and result")
    return result


def main(input_path="visits.csv", output_path="result.json"):
    result = summarise(load_visits(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result


if __name__ == "__main__":
    main()
