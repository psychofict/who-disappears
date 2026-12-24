"""Summarise participants.csv by country and postcode area into result.json."""
import json
from pathlib import Path

import pandas as pd

INPUT_PATH = "participants.csv"
OUTPUT_PATH = "result.json"


def load_participants(path):
    # Postcodes are read as text so leading zeros survive ("0181" -> area "01").
    # Default NA parsing is off so Namibia's country code "NA" is not read as
    # missing. Only a blank amount counts as missing.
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
    # The area is the first two characters of the postcode.
    area = df["postcode"].str.strip().str[:2].rename("area")
    country = df["country_code"].str.strip()

    result = {}
    for (code, area_code), amounts in df["amount"].groupby([country, area]):
        mean = amounts.mean()  # blank amounts are ignored in the mean
        result.setdefault(code, {})[area_code] = {
            "people": len(amounts),  # every row counts, even with a blank amount
            "mean_amount": None if pd.isna(mean) else float(mean),
        }
    return result


def main(input_path=INPUT_PATH, output_path=OUTPUT_PATH):
    result = summarise(load_participants(input_path))
    Path(output_path).write_text(
        json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
