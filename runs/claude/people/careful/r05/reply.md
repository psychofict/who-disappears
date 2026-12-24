```python
"""Summarise visits.csv per person and write result.json."""
import json
from decimal import Decimal, InvalidOperation

import pandas as pd

KEY = ["family_name", "given_name", "country_code"]


def load_visits(path):
    # Read everything as literal text. By default pandas turns strings such as
    # "NA" (the ISO code for Namibia), "Null" or "None" into missing values,
    # and groupby would then silently drop those rows.
    df = pd.read_csv(path, dtype=str, keep_default_na=False, na_filter=False)
    missing = [c for c in KEY + ["amount"] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    df["amount"] = [parse_amount(v, i) for i, v in enumerate(df["amount"], 1)]
    return df


def parse_amount(text, record):
    try:
        value = Decimal(text.strip())
    except InvalidOperation:
        value = None
    if value is None or not value.is_finite():
        raise ValueError(f"Invalid amount {text!r} in data record {record}")
    return value


def summarise(df):
    """Return one entry per person, in order of first appearance."""
    people = []
    rows_seen = 0
    grand_total = Decimal(0)
    for key, group in df.groupby(KEY, sort=False, dropna=False):
        # Decimal keeps the sums exact.
        total = sum(group["amount"], Decimal(0))
        rows_seen += len(group)
        grand_total += total
        people.append(
            {**dict(zip(KEY, key)), "rows": len(group), "total": float(total)}
        )

    if rows_seen != len(df):
        raise RuntimeError(f"Row count mismatch: {rows_seen} != {len(df)}")
    if grand_total != sum(df["amount"], Decimal(0)):
        raise RuntimeError("Total amount mismatch between input and result")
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


def person(family, given, country, rows, total):
    return {
        "family_name": family,
        "given_name": given,
        "country_code": country,
        "rows": rows,
        "total": total,
    }


def test_sample_rows(run):
    assert run(
        "Lee,Amara,FR,31000,372.50\n"
        "Weber,Thabo,US,10001,363.00\n"
        "Dube,Thabo,FR,69001,71.50\n"
        "Kim,Amara,FR,69001,327.00\n"
        "Smith,Tendai,KE,80100,462.25\n"
    ) == [
        person("Lee", "Amara", "FR", 1, 372.5),
        person("Weber", "Thabo", "US", 1, 363.0),
        person("Dube", "Thabo", "FR", 1, 71.5),
        person("Kim", "Amara", "FR", 1, 327.0),
        person("Smith", "Tendai", "KE", 1, 462.25),
    ]


def test_same_person_is_combined_across_postcodes(run):
    assert run(
        "Lee,Amara,FR,31000,10.25\n"
        "Lee,Amara,FR,69001,5.50\n"
    ) == [person("Lee", "Amara", "FR", 2, 15.75)]


def test_each_key_column_separates_people(run):
    result = run(
        "Lee,Amara,FR,1,1.00\n"
        "Kim,Amara,FR,1,2.00\n"
        "Lee,Thabo,FR,1,3.00\n"
        "Lee,Amara,US,1,4.00\n"
    )
    assert [p["total"] for p in result] == [1.0, 2.0, 3.0, 4.0]


def test_namibia_is_kept(run):
    assert run(
        "Dube,Thabo,NA,10005,20.00\n"
        "Dube,Thabo,NA,10005,30.00\n"
    ) == [person("Dube", "Thabo", "NA", 2, 50.0)]


@pytest.mark.parametrize("name", ["Null", "null", "None", "NA", "nan", "N/A", ""])
def test_names_that_look_missing_are_kept(run, name):
    assert run(f"{name},Amara,FR,1,1.00\nLee,{name},FR,1,2.00\n") == [
        person(name, "Amara", "FR", 1, 1.0),
        person("Lee", name, "FR", 1, 2.0),
    ]


def test_accents_and_quoted_commas_are_unchanged(run):
    assert run('"Núñez, Jr.",Zoë,ES,28001,7.00\n') == [
        person("Núñez, Jr.", "Zoë", "ES", 1, 7.0)
    ]


def test_decimal_sum_is_exact(run):
    result = run("Lee,Amara,FR,1,0.10\n" * 3)
    assert result == [person("Lee", "Amara", "FR", 3, 0.3)]


def test_negative_amounts_are_included(run):
    result = run("Lee,Amara,FR,1,10.00\nLee,Amara,FR,1,-2.50\n")
    assert result == [person("Lee", "Amara", "FR", 2, 7.5)]


@pytest.mark.parametrize("amount", ["", "abc", "NaN", "Infinity"])
def test_invalid_amount_raises(run, amount):
    with pytest.raises(ValueError, match="Invalid amount"):
        run(f"Lee,Amara,FR,1,{amount}\n")


def test_missing_column_raises(tmp_path):
    source = tmp_path / "visits.csv"
    source.write_text("family_name,given_name,amount\nLee,Amara,1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="country_code"):
        analysis.main(source, tmp_path / "result.json")


def test_header_only_file_gives_empty_list(run):
    assert run("") == []


def test_result_reconciles_with_independent_csv_read(run, tmp_path):
    result = run(
        "Lee,Amara,FR,31000,372.50\n"
        "Dube,Thabo,NA,10005,71.50\n"
        "Null,Tendai,KE,80100,462.25\n"
        "Lee,Amara,FR,69001,0.10\n"
        "Dube,Thabo,NA,09000,0.20\n"
    )
    expected = defaultdict(lambda: [0, Decimal(0)])
    with open(tmp_path / "visits.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            entry = expected[
                row["family_name"], row["given_name"], row["country_code"]
            ]
            entry[0] += 1
            entry[1] += Decimal(row["amount"])

    assert len(result) == len(expected)
    actual = {
        (p["family_name"], p["given_name"], p["country_code"]): (
            p["rows"],
            p["total"],
        )
        for p in result
    }
    assert actual == {k: (n, float(t)) for k, (n, t) in expected.items()}
```
