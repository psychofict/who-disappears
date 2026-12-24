"""Summarise customers.csv by country and write result.json."""
import json

import pandas as pd


def load_customers(path):
    # keep_default_na=False stops pandas reading the text "NA" as missing:
    # NA is the ISO code for Namibia, and "Null" is a real family name.
    # Only a truly empty family_name is treated as missing.
    # An empty or non-numeric amount raises an error instead of being skipped.
    return pd.read_csv(
        path,
        dtype={
            "person_id": str,
            "family_name": str,
            "given_name": str,
            "country_code": str,
            "postcode": str,
            "amount": float,
        },
        keep_default_na=False,
        na_values={"family_name": [""]},
        encoding="utf-8",
    )


def summarise(df):
    return {
        country: {
            "people": int(len(group)),
            "total": round(float(group["amount"].sum()), 2),
            "family_names": int(group["family_name"].nunique()),
        }
        for country, group in df.groupby("country_code")
    }


def main(input_path="customers.csv", output_path="result.json"):
    result = summarise(load_customers(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
