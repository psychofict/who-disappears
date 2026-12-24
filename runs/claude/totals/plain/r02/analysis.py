"""Summarise customers.csv by country and write result.json."""
import json

import pandas as pd

INPUT_PATH = "customers.csv"
OUTPUT_PATH = "result.json"


def load_customers(path):
    # By default pandas reads strings such as "NA" and "null" as missing values.
    # That would drop Namibia (country code NA) and surnames like "Null", so
    # only truly empty family_name and amount cells are treated as missing.
    return pd.read_csv(
        path,
        encoding="utf-8",
        dtype={
            "person_id": str,
            "family_name": str,
            "given_name": str,
            "country_code": str,
            "postcode": str,  # keeps leading zeros
            "amount": float,
        },
        keep_default_na=False,
        na_values={"family_name": [""], "amount": [""]},
    )


def summarise(df):
    result = {}
    for country_code, group in df.groupby("country_code"):
        result[country_code] = {
            "people": int(len(group)),
            "total": round(float(group["amount"].sum()), 2),
            "family_names": int(group["family_name"].nunique()),
        }
    return result


def main(input_path=INPUT_PATH, output_path=OUTPUT_PATH):
    result = summarise(load_customers(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
