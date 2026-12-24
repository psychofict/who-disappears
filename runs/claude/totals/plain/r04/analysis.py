"""Summarise customers.csv by country and write result.json."""
import json

import pandas as pd


def analyse(csv_path="customers.csv"):
    # Read everything as plain text and turn off pandas' missing-value guessing.
    # Otherwise "NA" (Namibia) and family names such as "Null" become NaN and
    # are dropped, and postcodes lose their leading zeros.
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False, encoding="utf-8")

    # Raises ValueError on a blank or non-numeric amount instead of skipping it.
    df["amount"] = df["amount"].astype(float)

    return {
        country: {
            "people": int(len(group)),
            "total": round(float(group["amount"].sum()), 2),
            "family_names": int(group["family_name"].nunique()),
        }
        for country, group in df.groupby("country_code")
    }


def main(csv_path="customers.csv", json_path="result.json"):
    result = analyse(csv_path)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
