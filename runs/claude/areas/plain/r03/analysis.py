"""Summarise participants.csv by country and postcode area into result.json."""
import json

import pandas as pd

INPUT_PATH = "participants.csv"
OUTPUT_PATH = "result.json"


def load_participants(path):
    # Read codes as text so postcodes keep leading zeros, and turn off default
    # NA parsing so that Namibia's country code "NA" is not treated as missing.
    return pd.read_csv(
        path,
        dtype={"country_code": str, "postcode": str, "amount": float},
        keep_default_na=False,
        na_values={"amount": [""]},
    )


def summarise(df):
    # The area is the first two characters of the postcode, so any
    # alphanumeric postcodes (e.g. "SW1A 1AA") are grouped as "SW".
    area = df["postcode"].str.strip().str[:2].rename("area")
    grouped = df.groupby(["country_code", area])["amount"].agg(["size", "mean"])

    result = {}
    for (country, area_code), row in grouped.iterrows():
        mean = row["mean"]
        result.setdefault(country, {})[area_code] = {
            "people": int(row["size"]),
            # Blank amounts are left out of the mean; all blank gives null.
            "mean_amount": None if pd.isna(mean) else float(mean),
        }
    return result


def main(input_path=INPUT_PATH, output_path=OUTPUT_PATH):
    result = summarise(load_participants(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False, allow_nan=False)


if __name__ == "__main__":
    main()
