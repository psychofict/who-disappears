"""Summarise visits.csv into one entry per person and write result.json."""
import json

import pandas as pd

PERSON = ["family_name", "given_name", "country_code"]


def summarise(csv_path):
    # keep_default_na=False stops pandas reading real text such as country code
    # "NA" (Namibia) or the surname "Null" as missing, which would make groupby
    # drop those people. A blank or non-numeric amount raises an error.
    visits = pd.read_csv(
        csv_path,
        dtype={**{col: str for col in PERSON}, "postcode": str, "amount": float},
        keep_default_na=False,
        encoding="utf-8",
    )
    grouped = visits.groupby(PERSON, sort=False, as_index=False).agg(
        rows=("amount", "size"),
        total=("amount", "sum"),
    )
    return [
        {
            "family_name": row.family_name,
            "given_name": row.given_name,
            "country_code": row.country_code,
            "rows": int(row.rows),
            "total": round(float(row.total), 2),
        }
        for row in grouped.itertuples(index=False)
    ]


def main(csv_path="visits.csv", json_path="result.json"):
    result = summarise(csv_path)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
