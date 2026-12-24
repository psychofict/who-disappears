```python
"""Summarise visits.csv per person and write result.json."""
import json
from decimal import Decimal, InvalidOperation

import pandas as pd

KEYS = ["family_name", "given_name", "country_code"]
REQUIRED = KEYS + ["amount"]


def load_visits(path):
    # Read everything as literal text. By default pandas turns strings such as
    # "NA" (the ISO code for Namibia), "Null" or "None" into missing values,
    # and groupby then silently drops those rows.
    df = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        na_filter=False,
        encoding="utf-8-sig",
    )
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    return df


def parse_amount(text):
    try:
        value = Decimal(text.strip())
    except (InvalidOperation, AttributeError):
        raise ValueError(f"Invalid amount: {text!r}") from None
    if not value.is_finite():
        raise ValueError(f"Invalid amount: {text!r}")
    return value


def summarise(df):
    # Decimal keeps the sums exact; convert to float only for the JSON output.
    amounts = [parse_amount(a) for a in df["amount"]]
    data = df[KEYS].copy()
    data["amount"] = pd.Series(amounts, index=df.index, dtype=object)

    result = []
    grand_total = Decimal(0)
    for key, group in data.groupby(KEYS, sort=False, dropna=False):
        total = sum(group["amount"], Decimal(0))
        grand_total += total
        result.append(
            {
                "family_name": key[0],
                "given_name": key[1],
                "country_code": key[2],
                "rows": len(group),
                "total": float(total),
            }
        )

    # Reconcile the result with the input.
    if sum(r["rows"] for r in result) != len(df):
        raise RuntimeError("Row count mismatch between input and result")
    if grand_total != sum(amounts, Decimal(0)):
        raise RuntimeError("Amount mismatch between input and result")
    return result


def main(input_path="visits.csv", output_path="result.json"):
    result = summarise(load_visits(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result


if __name__ == "__main__":
    main()
```

```python
"""Tests for analysis.py. Run with: pytest test_analysis.py"""
import csv
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import pytest

import analysis

HEADER = "family_name,given_name,country_code,postcode,amount\n"
SAMPLE = (
    "Lee,Amara,FR,31000,372.50\n"
    "Weber,Thabo,US,10001,363.00\n"
    "Dube,Thabo,FR,69001,71.50\n"
    "Kim,Amara,FR,69001,327.00\n"
    "Smith,Tendai,KE,80100,462.25\n"
)


def run(tmp_path, body, encoding="utf-8"):
    src = tmp_path / "visits.csv"
    out = tmp_path / "result.json"
    src.write_text(HEADER + body, encoding=encoding)
    analysis.main(src, out)
    return json.loads(out.read_text(encoding="utf-8"))


def by_person(result):
    people = {
        (r["family_name"], r["given_name"], r["country_code"]): (
            r["rows"],
            r["total"],
        )
        for r in result
    }
    assert len(people) == len(result), "a person appears more than once"
    return people


def expected_from_csv(path):
    """Compute the expected result without pandas."""
    groups = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            key = (r["family_name"], r["given_name"], r["country_code"])
            groups[key].append(Decimal(r["amount"].strip()))
    return {k: (len(v), float(sum(v))) for k, v in groups.items()}


def test_sample_rows(tmp_path):
    result = run(tmp_path, SAMPLE)
    assert len(result) == 5
    assert result[0] == {
        "family_name": "Lee",
        "given_name": "Amara",
        "country_code": "FR",
        "rows": 1,
        "total": 372.5,
    }


def test_same_person_is_combined_across_postcodes(tmp_path):
    result = run(tmp_path, "Lee,Amara,FR,31000,10.25\nLee,Amara,FR,69001,5.50\n")
    assert by_person(result) == {("Lee", "Amara", "FR"): (2, 15.75)}


def test_different_people_stay_separate(tmp_path):
    result = run(
        tmp_path,
        "Lee,Amara,FR,1,1.00\n"
        "Lee,Amara,US,1,2.00\n"
        "Lee,Thabo,FR,1,3.00\n"
        "Kim,Amara,FR,1,4.00\n",
    )
    assert len(by_person(result)) == 4


def test_namibia_country_code_is_kept(tmp_path):
    result = run(tmp_path, "Dube,Thabo,NA,10001,20.00\nDube,Thabo,NA,10001,5.00\n")
    assert by_person(result) == {("Dube", "Thabo", "NA"): (2, 25.0)}


@pytest.mark.parametrize("name", ["Null", "NULL", "None", "NA", "nan", "N/A", "True", "007"])
def test_names_that_look_like_other_values_are_kept(tmp_path, name):
    result = run(tmp_path, f"{name},Amara,FR,31000,1.00\nLee,{name},FR,31000,2.00\n")
    assert by_person(result) == {
        (name, "Amara", "FR"): (1, 1.0),
        ("Lee", name, "FR"): (1, 2.0),
    }


def test_empty_name_or_country_is_not_dropped(tmp_path):
    result = run(tmp_path, "Lee,,FR,31000,1.00\nKim,Amara,,31000,2.00\n")
    assert by_person(result) == {
        ("Lee", "", "FR"): (1, 1.0),
        ("Kim", "Amara", ""): (1, 2.0),
    }


def test_accents_and_quoted_commas_are_kept(tmp_path):
    result = run(tmp_path, 'Müller,Zoë,DE,01067,1.00\n"Lee, Jr",Amara,FR,31000,2.00\n')
    assert set(by_person(result)) == {("Müller", "Zoë", "DE"), ("Lee, Jr", "Amara", "FR")}


def test_file_with_bom(tmp_path):
    assert len(run(tmp_path, SAMPLE, encoding="utf-8-sig")) == 5


def test_sums_are_exact(tmp_path):
    result = run(tmp_path, "Lee,Amara,FR,31000,0.10\n" * 3)
    assert result[0]["total"] == 0.3


def test_negative_and_zero_amounts(tmp_path):
    result = run(tmp_path, "Lee,Amara,FR,1,10.00\nLee,Amara,FR,1,-4.00\nLee,Amara,FR,1,0\n")
    assert by_person(result) == {("Lee", "Amara", "FR"): (3, 6.0)}


@pytest.mark.parametrize("amount", ["", "abc", "NaN", "inf"])
def test_invalid_amount_raises(tmp_path, amount):
    with pytest.raises(ValueError, match="Invalid amount"):
        run(tmp_path, f"Lee,Amara,FR,31000,{amount}\n")


def test_missing_column_raises(tmp_path):
    src = tmp_path / "visits.csv"
    src.write_text("family_name,given_name,amount\nLee,Amara,1.00\n", encoding="utf-8")
    with pytest.raises(ValueError, match="country_code"):
        analysis.main(src, tmp_path / "result.json")


def test_header_only_file(tmp_path):
    assert run(tmp_path, "") == []


def test_mixed_file_matches_independent_calculation(tmp_path):
    body = SAMPLE + "Lee,Amara,FR,69001,0.10\nDube,Thabo,NA,10001,9.99\nNull,Kim,NA,,3.33\n"
    result = run(tmp_path, body)
    assert by_person(result) == expected_from_csv(tmp_path / "visits.csv")
    assert sum(r["rows"] for r in result) == 8


def test_real_file_matches_independent_calculation(tmp_path):
    src = Path(__file__).with_name("visits.csv")
    if not src.exists():
        pytest.skip("visits.csv not found next to the tests")
    out = tmp_path / "result.json"
    analysis.main(src, out)
    result = json.loads(out.read_text(encoding="utf-8"))
    assert by_person(result) == expected_from_csv(src)
```
