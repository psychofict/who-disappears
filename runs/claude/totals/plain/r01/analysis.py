"""Summarise customers.csv by country and write result.json.

Output shape:
    {"ZA": {"people": 3, "total": 837.5, "family_names": 3}, ...}

Notes:
- Every column is read as text first, so the Namibia code "NA" stays as "NA"
  instead of being turned into a missing value, and postcodes keep leading zeros.
- Country codes are trimmed and upper-cased. Family names are trimmed and
  compared exactly as written, so "Müller" and "Muller" count as two names.
- A blank amount is treated as missing and left out of the total. Any other
  amount that is not a number stops the script with an error.
- Blank family names are not counted as a family name.
"""

import json
import sys

import pandas as pd

REQUIRED_COLUMNS = ["person_id", "family_name", "given_name", "country_code", "postcode", "amount"]


def load(path):
    df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8")

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"customers file is missing columns: {', '.join(missing)}")

    df["country_code"] = df["country_code"].str.strip().str.upper()
    df["family_name"] = df["family_name"].str.strip()

    amount_text = df["amount"].str.strip().replace("", pd.NA)
    df["amount"] = pd.to_numeric(amount_text, errors="raise")
    return df


def summarise(df):
    result = {}
    for code, group in df.groupby("country_code", sort=True):
        names = group["family_name"]
        names = names[names != ""]
        result[str(code)] = {
            "people": int(len(group)),
            "total": round(float(group["amount"].sum()), 2),
            "family_names": int(names.nunique()),
        }
    return result


def main(input_path="customers.csv", output_path="result.json"):
    result = summarise(load(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, sort_keys=True)
    return result


if __name__ == "__main__":
    main(*sys.argv[1:3])
