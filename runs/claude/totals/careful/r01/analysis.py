"""Summarise customers.csv by country into result.json.

Every field is read as text, with pandas' missing-value detection turned off.
Otherwise the country code "NA" (Namibia) and family names such as "Null" or
"NA" would be treated as missing and dropped from the counts.

Bad input (invalid country code or amount) raises ValueError, so no row is
skipped silently. Blank family names are not counted as a distinct name, but
their rows still count towards "people" and "total".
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
    """Convert text to an exact Decimal, rejecting blanks, NaN and infinity."""
    try:
        value = Decimal(text)
    except InvalidOperation:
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
        raise ValueError(f"Expected columns {COLUMNS}, got {list(df.columns)}")
    # If rows have an extra field, pandas can use the first one as the index.
    if not isinstance(df.index, pd.RangeIndex):
        raise ValueError("Rows have more fields than the header")

    # Rows with too few fields may still produce missing values.
    df = df.fillna("")

    bad = df[~df["country_code"].str.fullmatch(r"[A-Z]{2}")]
    if not bad.empty:
        raise ValueError(
            f"Invalid country_code for person_id: {bad['person_id'].tolist()}"
        )
    return df


def summarise(df):
    amounts = [parse_amount(text) for text in df["amount"]]
    df = df.assign(amount=pd.Series(amounts, index=df.index, dtype=object))

    result = {}
    for code, group in df.groupby("country_code", sort=True, dropna=False):
        names = set(group["family_name"]) - {""}
        result[code] = {
            "people": len(group),
            "total": float(sum(group["amount"], Decimal("0"))),
            "family_names": len(names),
        }

    counted = sum(entry["people"] for entry in result.values())
    if counted != len(df):
        raise RuntimeError(f"Read {len(df)} rows but counted {counted}")
    return result


def main(input_path="customers.csv", output_path="result.json"):
    result = summarise(load_customers(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return result


if __name__ == "__main__":
    main()
