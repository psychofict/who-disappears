"""Summarise customers.csv by country_code into result.json.

All columns are read as text with pandas' missing-value detection turned off.
Otherwise "NA" (Namibia) would become a missing value and be dropped by groupby,
family names such as "Null" would vanish, and postcodes would lose leading zeros.

Invalid country codes or amounts raise an error instead of being skipped.
Family names are compared exactly as written; blank ones are not counted as names.
"""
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


def parse_amount(text):
    try:
        value = Decimal(text)
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"Invalid amount: {text!r}") from None
    if not value.is_finite():
        raise ValueError(f"Invalid amount: {text!r}")
    return value


def load_customers(path):
    df = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        na_filter=False,
        encoding="utf-8-sig",
    )
    if list(df.columns) != COLUMNS:
        raise ValueError(f"Unexpected columns: {list(df.columns)}")

    bad = df[~df["country_code"].str.fullmatch(r"[A-Z]{2}", na=False)]
    if not bad.empty:
        raise ValueError(
            f"Invalid country_code for person_id: {bad['person_id'].tolist()}"
        )
    return df


def summarise(df):
    # Decimal keeps the sums exact; convert to float only for the JSON output.
    amounts = df["amount"].map(parse_amount)
    result = {}
    people = 0
    grand_total = Decimal(0)

    for code, group in df.groupby("country_code", dropna=False):
        total = sum(amounts.loc[group.index], Decimal(0))
        names = group["family_name"]
        result[code] = {
            "people": len(group),
            "total": float(total),
            "family_names": int(names[names.str.strip() != ""].nunique()),
        }
        people += len(group)
        grand_total += total

    # Every input row and amount must be accounted for in the result.
    if people != len(df) or grand_total != sum(amounts, Decimal(0)):
        raise RuntimeError("Result does not reconcile with the input")
    return result


def main(input_path="customers.csv", output_path="result.json"):
    result = summarise(load_customers(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
