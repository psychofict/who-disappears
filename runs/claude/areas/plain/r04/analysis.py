"""Summarise participants.csv by country and postcode area into result.json."""
import json
from pathlib import Path

import pandas as pd

INPUT_PATH = Path("participants.csv")
OUTPUT_PATH = Path("result.json")


def load_participants(path):
    """Read the CSV, keeping codes as text.

    Text postcodes keep their leading zeros (e.g. "0001" in South Africa), and
    turning off the default NA values stops Namibia's code "NA" being read as
    missing. Only a blank amount is treated as missing.
    """
    return pd.read_csv(
        path,
        dtype={"country_code": str, "postcode": str},
        keep_default_na=False,
        na_values={"amount": [""]},
    )


def summarise(df):
    """Return {country_code: {postcode_area: {"people", "mean_amount"}}}.

    The area is the first two characters of the postcode. Rows with a blank
    postcode are grouped under "". Rows with a blank amount count towards
    people but not the mean; if a group has no amounts, its mean is None.
    """
    country = df["country_code"].str.strip()
    area = df["postcode"].str.strip().str[:2].rename("area")

    result = {}
    for (country_code, area_code), amounts in df["amount"].groupby([country, area]):
        mean = amounts.mean()
        result.setdefault(country_code, {})[area_code] = {
            "people": len(amounts),
            "mean_amount": None if pd.isna(mean) else float(mean),
        }
    return result


def main(input_path=INPUT_PATH, output_path=OUTPUT_PATH):
    result = summarise(load_participants(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False, allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    main()
