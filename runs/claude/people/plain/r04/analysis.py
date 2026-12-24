"""Summarise visits.csv per person and write the result to result.json."""
import json

import pandas as pd

KEYS = ["family_name", "given_name", "country_code"]


def load_visits(path):
    # keep_default_na=False stops pandas reading real text such as "NA"
    # (Namibia's country code) or the surname "Null" as missing values,
    # which groupby would then silently drop.
    # A blank or non-numeric amount raises ValueError.
    return pd.read_csv(
        path,
        dtype={**{key: str for key in KEYS}, "postcode": str, "amount": float},
        keep_default_na=False,
    )


def summarise(visits):
    """Return one dict per person, in order of first appearance."""
    grouped = visits.groupby(KEYS, sort=False, as_index=False).agg(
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


def main(input_path="visits.csv", output_path="result.json"):
    result = summarise(load_visits(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
