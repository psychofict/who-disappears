"""Summarise participants.csv by country and postcode area into result.json."""
import json

import pandas as pd

INPUT_PATH = "participants.csv"
OUTPUT_PATH = "result.json"


def load_participants(path):
    # Postcodes stay as text so leading zeros survive (e.g. "0001" in ZA).
    # Default NA parsing is off so Namibia's code "NA" is not read as missing;
    # only an empty amount counts as missing.
    return pd.read_csv(
        path,
        dtype={"country_code": str, "postcode": str, "amount": float},
        keep_default_na=False,
        na_values={"amount": [""]},
    )


def summarise(df):
    """Return {country_code: {area: {"people": int, "mean_amount": float}}}.

    The area is the first two characters of the postcode. Rows with a blank
    postcode are grouped under "". Missing amounts count towards people but
    not the mean; if a group has no amounts, its mean is None.
    """
    data = pd.DataFrame(
        {
            "country": df["country_code"].str.strip(),
            "area": df["postcode"].str.strip().str[:2],
            "amount": df["amount"],
        }
    )
    grouped = data.groupby(["country", "area"])["amount"].agg(["size", "mean"])

    result = {}
    for (country, area), row in grouped.iterrows():
        mean = row["mean"]
        result.setdefault(country, {})[area] = {
            "people": int(row["size"]),
            "mean_amount": None if pd.isna(mean) else float(mean),
        }
    return result


def main(input_path=INPUT_PATH, output_path=OUTPUT_PATH):
    result = summarise(load_participants(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False, allow_nan=False)


if __name__ == "__main__":
    main()
