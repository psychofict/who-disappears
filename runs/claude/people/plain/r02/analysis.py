# analysis.py
import json

import pandas as pd

KEYS = ["family_name", "given_name", "country_code"]


def load_visits(path):
    # Read everything as text and turn off pandas' missing-value detection:
    # otherwise "NA" (Namibia) and names such as "Null" become NaN and
    # groupby silently drops those rows. Text also keeps leading zeros in postcodes.
    df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8")
    # Raises ValueError on a blank or malformed amount rather than skipping it.
    df["amount"] = df["amount"].astype(float)
    return df


def summarise(df):
    # One entry per person, in order of first appearance.
    grouped = df.groupby(KEYS, sort=False, as_index=False).agg(
        rows=("amount", "size"),
        total=("amount", "sum"),
    )
    return [
        {
            "family_name": r["family_name"],
            "given_name": r["given_name"],
            "country_code": r["country_code"],
            "rows": int(r["rows"]),
            "total": round(float(r["total"]), 2),
        }
        for r in grouped.to_dict("records")
    ]


def main(input_path="visits.csv", output_path="result.json"):
    result = summarise(load_visits(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
