```python
"""Summarise visits.csv per person and write result.json."""
import json
from decimal import Decimal, InvalidOperation

import pandas as pd

KEYS = ["family_name", "given_name", "country_code"]


def parse_amount(value):
    """Convert to an exact Decimal; reject blank or invalid amounts."""
    try:
        amount = Decimal(str(value).strip())
    except InvalidOperation:
        raise ValueError(f"Invalid amount: {value!r}") from None
    if not amount.is_finite():
        raise ValueError(f"Invalid amount: {value!r}")
    return amount


def load_visits(path):
    # Read everything as text and turn off missing-value detection. Otherwise
    # pandas reads "NA" (Namibia), or a name such as "Null", as missing, and
    # groupby then drops those rows. It also keeps leading zeros in postcodes.
    df = pd.read_csv(
        path, dtype=str, keep_default_na=False, na_filter=False,
        encoding="utf-8-sig",
    )
    missing = [c for c in KEYS + ["amount"] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    amounts = [parse_amount(v) for v in df["amount"]]
    df["amount"] = pd.Series(amounts, index=df.index, dtype=object)
    return df


def summarise(df):
    """Return one entry per person, in order of first appearance."""
    result = []
    grand_total = Decimal(0)
    for key, group in df.groupby(KEYS, sort=False, dropna=False):
        total = sum(group["amount"], Decimal(0))
        grand_total += total
        result.append({
            **dict(zip(KEYS, key)),
            "rows": len(group),
            "total": float(total),
        })

    # Reconcile the result with the input before anything is written.
    if sum(entry["rows"] for entry in result) != len(df):
        raise RuntimeError("Row count mismatch between input and result")
    if grand_total != sum(df["amount"], Decimal(0)):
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


def run(tmp_path, body):
    source = tmp_path / "visits.csv"
    output = tmp_path / "result.json"
    source.write_text(HEADER + body, encoding="utf-8")
    analysis.main(source, output)
    return json.loads(output.read_text(encoding="utf-8"))


def check_against_source(source, result):
    """Recompute the answer without pandas and compare every person."""
    expected = defaultdict(lambda: [0, Decimal(0)])
    with open(source, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            entry = expected[tuple(row[k] for k in analysis.KEYS)]
            entry[0] += 1
            entry[1] += Decimal(row["amount"].strip())

    actual = {
        tuple(r[k] for k in analysis.KEYS): (r["rows"], r["total"])
        for r in result
    }
    assert len(actual) == len(result), "a person appears more than once"
    assert actual == {k: (n, float(t)) for k, (n, t) in expected.items()}


def test_sample_rows(tmp_path):
    result = run(tmp_path, SAMPLE)
    assert len(result) == 5
    assert result[0] == {
        "family_name": "Lee", "given_name": "Amara", "country_code": "FR",
        "rows": 1, "total": 372.5,
    }
    check_against_source(tmp_path / "visits.csv", result)


def test_same_person_is_combined_across_postcodes(tmp_path):
    result = run(tmp_path, SAMPLE + "Lee,Amara,FR,69001,10.25\n")
    lee = [r for r in result if r["family_name"] == "Lee"]
    assert len(lee) == 1
    assert (lee[0]["rows"], lee[0]["total"]) == (2, 382.75)


def test_each_key_column_separates_people(tmp_path):
    result = run(
        tmp_path,
        "Lee,Amara,FR,1,1.00\n"
        "Lee,Amara,US,1,2.00\n"
        "Lee,Thabo,FR,1,3.00\n"
        "Kim,Amara,FR,1,4.00\n",
    )
    assert [r["total"] for r in result] == [1.0, 2.0, 3.0, 4.0]


def test_namibia_is_not_treated_as_missing(tmp_path):
    result = run(tmp_path, "Dube,Tendai,NA,10001,20.00\n"
                           "Dube,Tendai,NA,10001,5.50\n")
    assert result == [{
        "family_name": "Dube", "given_name": "Tendai", "country_code": "NA",
        "rows": 2, "total": 25.5,
    }]


@pytest.mark.parametrize("name", ["Null", "None", "NA", "nan", "True", "007"])
def test_unusual_names_are_unchanged(tmp_path, name):
    result = run(tmp_path, f"{name},{name},FR,31000,1.00\n")
    assert len(result) == 1
    assert result[0]["family_name"] == name
    assert result[0]["given_name"] == name


def test_blank_key_field_is_kept(tmp_path):
    result = run(tmp_path, "Lee,,FR,31000,1.00\n")
    assert len(result) == 1
    assert result[0]["given_name"] == ""


def test_accents_and_quoted_commas_are_unchanged(tmp_path):
    result = run(tmp_path, '"Núñez, Jr",Zoë,ES,08001,1.00\n')
    assert result[0]["family_name"] == "Núñez, Jr"
    assert result[0]["given_name"] == "Zoë"


def test_totals_are_exact(tmp_path):
    result = run(tmp_path, "Lee,Amara,FR,1,0.10\nLee,Amara,FR,1,0.20\n")
    assert result[0]["total"] == 0.3


def test_postcode_keeps_leading_zero(tmp_path):
    source = tmp_path / "visits.csv"
    source.write_text(HEADER + "Lee,Amara,FR,01000,1.00\n", encoding="utf-8")
    assert analysis.load_visits(source)["postcode"].tolist() == ["01000"]


@pytest.mark.parametrize("amount", ["", "abc", "NaN", "inf"])
def test_invalid_amount_raises_and_writes_nothing(tmp_path, amount):
    with pytest.raises(ValueError, match="Invalid amount"):
        run(tmp_path, f"Lee,Amara,FR,31000,{amount}\n")
    assert not (tmp_path / "result.json").exists()


def test_header_only_file_gives_empty_list(tmp_path):
    assert run(tmp_path, "") == []


def test_real_file_reconciles(tmp_path):
    source = Path(__file__).with_name("visits.csv")
    if not source.exists():
        pytest.skip("visits.csv is not next to the tests")
    output = tmp_path / "result.json"
    analysis.main(source, output)
    check_against_source(source, json.loads(output.read_text(encoding="utf-8")))
```
