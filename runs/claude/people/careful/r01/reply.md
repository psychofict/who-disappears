```python
"""Summarise visits.csv per person and write result.json."""
import json
from decimal import Decimal, InvalidOperation

import pandas as pd

KEYS = ["family_name", "given_name", "country_code"]


def parse_amount(text):
    """Convert to Decimal so sums are exact; reject missing or invalid amounts."""
    try:
        value = Decimal(text)
    except InvalidOperation:
        raise ValueError(f"Invalid amount: {text!r}") from None
    if not value.is_finite():
        raise ValueError(f"Invalid amount: {text!r}")
    return value


def load_visits(path):
    # Read everything as text and turn off NA detection. Otherwise pandas reads
    # "NA" (Namibia) and names such as "Null" as missing, and groupby drops them.
    return pd.read_csv(
        path, dtype=str, keep_default_na=False, na_filter=False, encoding="utf-8-sig"
    )


def summarise(df):
    amounts = [parse_amount(text) for text in df["amount"]]
    data = df[KEYS].copy()
    data["amount"] = pd.Series(amounts, index=df.index, dtype=object)

    result = []
    total_rows = 0
    grand_total = Decimal(0)
    for key, group in data.groupby(KEYS, sort=False, dropna=False):
        total = sum(group["amount"], Decimal(0))
        total_rows += len(group)
        grand_total += total
        result.append({**dict(zip(KEYS, key)), "rows": len(group), "total": float(total)})

    # Reconcile the groups with the input before anything is written.
    if total_rows != len(df):
        raise RuntimeError(f"Row count mismatch: {len(df)} in, {total_rows} out")
    if grand_total != sum(amounts, Decimal(0)):
        raise RuntimeError("Amount total mismatch between input and result")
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
import csv
import json
from collections import defaultdict
from decimal import Decimal

import pytest

import analysis

HEADER = "family_name,given_name,country_code,postcode,amount\n"


def run(tmp_path, body):
    source = tmp_path / "visits.csv"
    target = tmp_path / "result.json"
    source.write_text(HEADER + body, encoding="utf-8")
    analysis.main(source, target)
    return json.loads(target.read_text(encoding="utf-8"))


def test_sample_rows(tmp_path):
    result = run(
        tmp_path,
        "Lee,Amara,FR,31000,372.50\n"
        "Weber,Thabo,US,10001,363.00\n"
        "Dube,Thabo,FR,69001,71.50\n"
        "Kim,Amara,FR,69001,327.00\n"
        "Smith,Tendai,KE,80100,462.25\n",
    )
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
    assert len(result) == 1
    assert result[0]["rows"] == 2
    assert result[0]["total"] == 15.75


def test_different_country_or_name_stays_separate(tmp_path):
    result = run(
        tmp_path,
        "Lee,Amara,FR,1,1.00\nLee,Amara,US,1,2.00\nLee,Thabo,FR,1,4.00\n",
    )
    assert [r["total"] for r in result] == [1.0, 2.0, 4.0]


def test_namibia_is_kept(tmp_path):
    result = run(tmp_path, "Dube,Thabo,NA,10001,20.00\nDube,Thabo,NA,10001,30.00\n")
    assert result == [
        {
            "family_name": "Dube",
            "given_name": "Thabo",
            "country_code": "NA",
            "rows": 2,
            "total": 50.0,
        }
    ]


@pytest.mark.parametrize("name", ["Null", "null", "None", "NA", "nan", "True", "007", ""])
def test_unusual_names_are_unchanged(tmp_path, name):
    result = run(tmp_path, f"{name},Amara,FR,31000,1.00\nLee,{name},FR,31000,2.00\n")
    assert len(result) == 2
    assert result[0]["family_name"] == name
    assert result[1]["given_name"] == name


def test_accents_and_quoted_commas_are_unchanged(tmp_path):
    result = run(tmp_path, '"Núñez, Jr",Zoë,ES,08001,1.00\n')
    assert result[0]["family_name"] == "Núñez, Jr"
    assert result[0]["given_name"] == "Zoë"


def test_decimal_sum_is_exact(tmp_path):
    result = run(tmp_path, "Lee,Amara,FR,1,0.10\nLee,Amara,FR,1,0.20\n")
    assert result[0]["total"] == 0.3


@pytest.mark.parametrize("amount", ["", "abc", "NaN", "Infinity"])
def test_invalid_amount_raises_and_writes_nothing(tmp_path, amount):
    with pytest.raises(ValueError, match="Invalid amount"):
        run(tmp_path, f"Lee,Amara,FR,31000,{amount}\n")
    assert not (tmp_path / "result.json").exists()


def test_header_only_file_gives_empty_list(tmp_path):
    assert run(tmp_path, "") == []


def test_result_matches_independent_csv_calculation(tmp_path):
    result = run(
        tmp_path,
        "Lee,Amara,FR,31000,372.50\n"
        "Dube,Thabo,NA,10001,71.50\n"
        "Null,Tendai,KE,80100,462.25\n"
        "Lee,Amara,FR,69001,-12.35\n"
        "Dube,Thabo,NA,10002,0.10\n",
    )
    expected = defaultdict(lambda: [0, Decimal(0)])
    with open(tmp_path / "visits.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            entry = expected[tuple(row[k] for k in analysis.KEYS)]
            entry[0] += 1
            entry[1] += Decimal(row["amount"])

    actual = {
        tuple(r[k] for k in analysis.KEYS): (r["rows"], r["total"]) for r in result
    }
    assert len(result) == len(expected)
    assert actual == {k: (n, float(total)) for k, (n, total) in expected.items()}
```
