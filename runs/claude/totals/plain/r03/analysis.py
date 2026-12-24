"""Summarise customers.csv by country and write result.json."""
import json

import pandas as pd


def load_customers(path):
    # keep_default_na=False stops pandas from reading Namibia's code "NA", or
    # family names such as "Null", as missing values. Only empty cells in
    # family_name and amount are treated as missing.
    return pd.read_csv(
        path,
        encoding="utf-8",
        dtype={
            "person_id": str,
            "family_name": str,
            "given_name": str,
            "country_code": str,
            "postcode": str,
            "amount": float,
        },
        keep_default_na=False,
        na_values={"family_name": [""], "amount": [""]},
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
