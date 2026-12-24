"""Summarise participants.csv by country and postcode area into result.json."""
import json

import pandas as pd

INPUT_PATH = "participants.csv"
OUTPUT_PATH = "result.json"


def load_participants(path):
    # Read codes as text so postcodes keep leading zeros (e.g. "0002"), and turn
    # off default NA parsing so country code "NA" (Namibia) is not read as missing.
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
        na_values={"amount": [""]},
    )


def summarise(df):
    country = df["country_code"].str.strip()
    area = df["postcode"].str.strip().str[:2].rename("area")

    result = {}
    for (country_code, area_code), amounts in df["amount"].groupby([country, area]):
        mean = amounts.mean()  # ignores blank amounts
        result.setdefault(country_code, {})[area_code] = {
            "people": len(amounts),
            # NaN is not valid JSON, so use null if every amount is blank.
            "mean_amount": None if pd.isna(mean) else float(mean),
        }
    return result


def main(input_path=INPUT_PATH, output_path=OUTPUT_PATH):
    result = summarise(load_participants(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False, allow_nan=False)


if __name__ == "__main__":
    main()
