```python
"""Summarise visits.csv into result.json, one entry per person."""
import json
from decimal import Decimal, InvalidOperation

import pandas as pd

KEYS = ["family_name", "given_name", "country_code"]


def parse_amount(value):
    try:
        amount = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"Invalid amount: {value!r}") from None
    if not amount.is_finite():
        raise ValueError(f"Invalid amount: {value!r}")
    return amount


def load_visits(path):
    # Read everything as literal text. By default pandas turns strings such as
    # "NA" (the ISO code for Namibia) or the surname "Null" into missing values,
    # and groupby then silently drops those rows.
    df = pd.read_csv(path, dtype=str, keep_default_na=False, na_filter=False)
    missing = [c for c in KEYS + ["amount"] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    # Decimal keeps the sums exact.
    df["amount"] = pd.Series(
        [parse_amount(v) for v in df["amount"]], index=df.index, dtype=object
    )
    return df


def summarise(df):
    people = []
    rows_seen = 0
    total_seen = Decimal(0)

    # dropna=False keeps every key; sort=False keeps first-appearance order.
    for key, group in df.groupby(KEYS, sort=False, dropna=False):
        total = sum(group["amount"], Decimal(0))
        rows_seen += len(group)
        total_seen += total
        people.append(
            {
                **dict(zip(KEYS, key)),
                "rows": len(group),
                "total": float(total),
            }
        )

    # Reconcile the result with the input before anything is written.
    if rows_seen != len(df):
        raise RuntimeError(f"Row mismatch: {len(df)} read, {rows_seen} grouped")
    if total_seen != sum(df["amount"], Decimal(0)):
        raise RuntimeError("Amount mismatch between input and result")
    return people


def main(input_path="visits.csv", output_path="result.json"):
    result = summarise(load_visits(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result


if __name__ == "__main__":
    main()
```

```python
import csv
import json
from collections import defaultdict
from decimal import Decimal

import pytest

import analysis

HEADER = "family_name,given_name,country_code,postcode,amount\n"


@pytest.fixture
def run(tmp_path):
    def _run(body):
        source = tmp_path / "visits.csv"
        target = tmp_path / "result.json"
        source.write_text(HEADER + body, encoding="utf-8")
        analysis.main(source, target)
        return json.loads(target.read_text(encoding="utf-8"))

    return _run


def test_sample_rows(run):
    result = run(
        "Lee,Amara,FR,31000,372.50\n"
        "Weber,Thabo,US,10001,363.00\n"
        "Dube,Thabo,FR,69001,71.50\n"
        "Kim,Amara,FR,69001,327.00\n"
        "Smith,Tendai,KE,80100,462.25\n"
    )
    assert len(result) == 5
    assert result[0] == {
        "family_name": "Lee",
        "given_name": "Amara",
        "country_code": "FR",
        "rows": 1,
        "total": 372.5,
    }


def test_same_person_is_combined_across_postcodes(run):
    result = run("Lee,Amara,FR,31000,10.25\nLee,Amara,FR,69001,5.50\n")
    assert len(result) == 1
    assert result[0]["rows"] == 2
    assert result[0]["total"] == 15.75


def test_people_differing_in_one_key_stay_separate(run):
    result = run(
        "Lee,Amara,FR,1,1.00\n"
        "Lee,Amara,US,1,2.00\n"
        "Lee,Thabo,FR,1,3.00\n"
        "Kim,Amara,FR,1,4.00\n"
    )
    assert [r["total"] for r in result] == [1.0, 2.0, 3.0, 4.0]


def test_namibia_is_kept(run):
    result = run("Dube,Thabo,NA,10001,20.00\nDube,Thabo,NA,10001,5.00\n")
    assert result == [
        {
            "family_name": "Dube",
            "given_name": "Thabo",
            "country_code": "NA",
            "rows": 2,
            "total": 25.0,
        }
    ]


@pytest.mark.parametrize("name", ["Null", "None", "NA", "nan", "True", "007", ""])
def test_names_are_kept_as_text(run, name):
    result = run(f"{name},Amara,FR,31000,1.00\nLee,{name},FR,31000,2.00\n")
    assert len(result) == 2
    assert result[0]["family_name"] == name
    assert result[1]["given_name"] == name


def test_accented_and_quoted_names(run):
    result = run('"Núñez, Jr",Zoë,ES,28001,1.00\n')
    assert result[0]["family_name"] == "Núñez, Jr"
    assert result[0]["given_name"] == "Zoë"


def test_totals_are_exact(run):
    result = run("Lee,Amara,FR,1,0.10\n" * 3)
    assert result[0]["total"] == 0.3


@pytest.mark.parametrize("amount", ["", "abc", "NaN", "inf"])
def test_invalid_amount_raises(run, amount):
    with pytest.raises(ValueError, match="Invalid amount"):
        run(f"Lee,Amara,FR,31000,{amount}\n")


def test_empty_file_gives_empty_list(run):
    assert run("") == []


def test_result_matches_independent_calculation(run):
    body = (
        "Lee,Amara,FR,31000,372.50\n"
        "Dube,Thabo,NA,10001,71.50\n"
        "Null,Tendai,KE,80100,462.25\n"
        "Lee,Amara,FR,69001,0.10\n"
        "Dube,Thabo,NA,10001,-5.20\n"
        "Dube,Thabo,FR,01000,9.99\n"
    )
    result = run(body)

    expected = defaultdict(lambda: [0, Decimal(0)])
    for row in csv.DictReader((HEADER + body).splitlines()):
        entry = expected[tuple(row[k] for k in analysis.KEYS)]
        entry[0] += 1
        entry[1] += Decimal(row["amount"])

    actual = {
        tuple(r[k] for k in analysis.KEYS): (r["rows"], r["total"]) for r in result
    }
    assert len(actual) == len(result)
    assert actual == {k: (n, float(t)) for k, (n, t) in expected.items()}
    assert sum(r["rows"] for r in result) == 6
```
