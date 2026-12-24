"""Summarise visits.csv per person and write result.json."""
import json

import pandas as pd

PERSON = ["family_name", "given_name", "country_code"]


def load_visits(path):
    # keep_default_na=False stops pandas from turning real text into missing
    # values: "NA" is the ISO code for Namibia, and "Null" is a real surname.
    # Only a blank amount is treated as missing.
    # Reading postcode as text preserves leading zeros.
    return pd.read_csv(
        path,
        dtype={
            "family_name": str,
            "given_name": str,
            "country_code": str,
            "postcode": str,
            "amount": float,
        },
        keep_default_na=False,
        na_values={"amount": [""]},
    )


def summarise(visits):
    """Return one dict per person, in order of first appearance."""
    grouped = visits.groupby(PERSON, sort=False, dropna=False)["amount"]
    summary = grouped.agg(rows="size", total="sum").reset_index()
    return [
        {
            "family_name": row.family_name,
            "given_name": row.given_name,
            "country_code": row.country_code,
            "rows": int(row.rows),
            "total": round(float(row.total), 2),
        }
        for row in summary.itertuples(index=False)
    ]


def main(input_path="visits.csv", output_path="result.json"):
    result = summarise(load_visits(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
