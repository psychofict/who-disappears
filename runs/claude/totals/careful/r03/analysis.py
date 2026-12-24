"""Summarise customers.csv by country_code into result.json."""
import json
from decimal import Decimal, InvalidOperation

import pandas as pd

COLUMNS = [
    "person_id",
    "family_name",
    "given_name",
    "country_code",
    "postcode",
    "amount",
]


def parse_amount(value):
    """Convert text to an exact Decimal, rejecting blank or invalid amounts."""
    try:
        amount = Decimal(value)
    except InvalidOperation:
        raise ValueError(f"Invalid amount: {value!r}") from None
    if not amount.is_finite():
        raise ValueError(f"Invalid amount: {value!r}")
    return amount


def load_customers(path):
    # Read everything as literal text. By default pandas turns "NA" (the code
    # for Namibia) and surnames such as "Null" into missing values, and
    # strips leading zeros from postcodes.
    df = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        na_filter=False,
        encoding="utf-8-sig",
    )
    if list(df.columns) != COLUMNS:
        raise ValueError(f"Unexpected columns: {list(df.columns)}")
    df["amount"] = pd.Series(
        [parse_amount(v) for v in df["amount"]], index=df.index, dtype=object
    )
    return df


def summarise(df):
    result = {}
    people = 0
    total = Decimal(0)

    for code, group in df.groupby("country_code", dropna=False):
        group_total = sum(group["amount"], Decimal(0))
        people += len(group)
        total += group_total
        result[code] = {
            "people": len(group),
            "total": float(group_total),
            "family_names": int(group["family_name"].nunique(dropna=False)),
        }

    # Every input row and amount must be accounted for.
    if people != len(df):
        raise RuntimeError(f"Read {len(df)} rows but summarised {people}")
    if total != sum(df["amount"], Decimal(0)):
        raise RuntimeError("Summarised total does not match the input total")
    return result


def main(input_path="customers.csv", output_path="result.json"):
    result = summarise(load_customers(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
