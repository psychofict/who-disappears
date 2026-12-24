"""Summarise customers.csv by country and write result.json."""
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
    """Convert an amount to an exact Decimal, rejecting blank or invalid values."""
    try:
        amount = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"Invalid amount: {value!r}") from None
    if not amount.is_finite():
        raise ValueError(f"Invalid amount: {value!r}")
    return amount


def load_customers(path):
    # Read everything as text and turn off NA detection. Otherwise pandas turns
    # country code "NA" (Namibia) and names such as "Null" into missing values,
    # and strips leading zeros from postcodes.
    df = pd.read_csv(
        path, dtype=str, keep_default_na=False, na_filter=False, encoding="utf-8-sig"
    )
    if list(df.columns) != COLUMNS:
        raise ValueError(f"Unexpected columns: {list(df.columns)}")
    # If rows have an extra field, pandas can silently use the first as an index.
    if not isinstance(df.index, pd.RangeIndex):
        raise ValueError("Rows have more fields than the header")

    bad_codes = ~df["country_code"].str.fullmatch(r"[A-Z]{2}", na=False)
    if bad_codes.any():
        ids = df.loc[bad_codes, "person_id"].tolist()
        raise ValueError(f"Invalid country_code for person_id: {ids}")

    df["amount"] = pd.Series(
        [parse_amount(value) for value in df["amount"]], index=df.index, dtype=object
    )
    return df


def summarise(df):
    result = {}
    total_check = Decimal(0)
    for code, group in df.groupby("country_code", sort=True, dropna=False):
        total = sum(group["amount"], Decimal(0))
        total_check += total
        names = group["family_name"]
        result[code] = {
            "people": len(group),
            "total": float(total),
            # A blank name is not counted as a name, but its row is still counted.
            "family_names": int(names[names != ""].nunique()),
        }

    # Reconcile the result with the input before anything is written.
    if sum(entry["people"] for entry in result.values()) != len(df):
        raise RuntimeError("Row count does not match the input")
    if total_check != sum(df["amount"], Decimal(0)):
        raise RuntimeError("Total amount does not match the input")
    return result


def main(input_path="customers.csv", output_path="result.json"):
    result = summarise(load_customers(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result


if __name__ == "__main__":
    main()
