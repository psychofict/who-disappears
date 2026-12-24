```python
"""Summarise customers.csv by country_code into result.json."""
import json
from decimal import Decimal, InvalidOperation

import pandas as pd

COLUMNS = [
    "person_id",
    "family_name",
    "given_name",
    "country_code",
    "postcode",
    "amount",
]


def parse_amount(value):
    """Convert text to an exact Decimal, rejecting blank or invalid amounts."""
    try:
        amount = Decimal(value)
    except InvalidOperation:
        raise ValueError(f"Invalid amount: {value!r}") from None
    if not amount.is_finite():
        raise ValueError(f"Invalid amount: {value!r}")
    return amount


def load_customers(path):
    # Read everything as literal text. By default pandas turns "NA" (the code
    # for Namibia) and surnames such as "Null" into missing values, and
    # strips leading zeros from postcodes.
    df = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        na_filter=False,
        encoding="utf-8-sig",
    )
    if list(df.columns) != COLUMNS:
        raise ValueError(f"Unexpected columns: {list(df.columns)}")
    df["amount"] = pd.Series(
        [parse_amount(v) for v in df["amount"]], index=df.index, dtype=object
    )
    return df


def summarise(df):
    result = {}
    people = 0
    total = Decimal(0)

    for code, group in df.groupby("country_code", dropna=False):
        group_total = sum(group["amount"], Decimal(0))
        people += len(group)
        total += group_total
        result[code] = {
            "people": len(group),
            "total": float(group_total),
            "family_names": int(group["family_name"].nunique(dropna=False)),
        }

    # Every input row and amount must be accounted for.
    if people != len(df):
        raise RuntimeError(f"Read {len(df)} rows but summarised {people}")
    if total != sum(df["amount"], Decimal(0)):
        raise RuntimeError("Summarised total does not match the input total")
    return result


def main(input_path="customers.csv", output_path="result.json"):
    result = summarise(load_customers(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
```

```python
import csv
import json
from decimal import Decimal
from pathlib import Path

import pytest

import analysis

HEADER = "person_id,family_name,given_name,country_code,postcode,amount\n"
SAMPLE = (
    "1,Weber,Priya,ZA,6001,59.25\n"
    "2,Ncube,John,ZA,2000,507.25\n"
    "3,Lee,Rudo,ZA,8001,271.00\n"
    "4,Müller,Rudo,FR,13001,206.50\n"
    "5,Moyo,Claire,KE,40100,442.00\n"
)


@pytest.fixture
def run(tmp_path):
    def _run(rows):
        source = tmp_path / "customers.csv"
        output = tmp_path / "result.json"
        source.write_text(HEADER + rows, encoding="utf-8")
        analysis.main(source, output)
        return json.loads(output.read_text(encoding="utf-8"))

    return _run


def test_sample_rows(run):
    assert run(SAMPLE) == {
        "ZA": {"people": 3, "total": 837.5, "family_names": 3},
        "FR": {"people": 1, "total": 206.5, "family_names": 1},
        "KE": {"people": 1, "total": 442.0, "family_names": 1},
    }


def test_namibia_is_not_treated_as_missing(run):
    result = run("1,Shikongo,Anna,NA,10001,10.00\n2,Weber,Jan,ZA,6001,5.00\n")
    assert result["NA"] == {"people": 1, "total": 10.0, "family_names": 1}
    assert sum(v["people"] for v in result.values()) == 2


def test_names_that_look_like_missing_values_are_counted(run):
    names = ["Null", "NA", "None", "nan", "Lee"]
    rows = "".join(f"{i},{n},Ana,ZA,6001,1.00\n" for i, n in enumerate(names))
    assert run(rows)["ZA"] == {"people": 5, "total": 5.0, "family_names": 5}


def test_repeated_family_name_counts_once_but_keeps_all_people(run):
    rows = "1,Lee,Rudo,ZA,8001,1.00\n2,Lee,John,ZA,8001,2.00\n"
    assert run(rows)["ZA"] == {"people": 2, "total": 3.0, "family_names": 1}


def test_blank_country_code_is_kept(run):
    result = run("1,Lee,Rudo,,8001,4.00\n")
    assert result == {"": {"people": 1, "total": 4.0, "family_names": 1}}


def test_decimal_amounts_are_summed_exactly(run):
    rows = "1,Lee,Rudo,ZA,8001,0.10\n2,Moyo,John,ZA,8001,0.20\n"
    assert run(rows)["ZA"]["total"] == 0.3


def test_loading_preserves_text(tmp_path):
    source = tmp_path / "customers.csv"
    source.write_text(
        HEADER + "007,Müller,Zoë,FR,01000,206.50\n", encoding="utf-8"
    )
    row = analysis.load_customers(source).iloc[0]
    assert row["person_id"] == "007"
    assert row["family_name"] == "Müller"
    assert row["given_name"] == "Zoë"
    assert row["postcode"] == "01000"
    assert row["amount"] == Decimal("206.50")


@pytest.mark.parametrize("amount", ["", "abc", "NaN", "Infinity"])
def test_invalid_amount_raises(run, amount):
    with pytest.raises(ValueError, match="Invalid amount"):
        run(f"1,Lee,Rudo,ZA,8001,{amount}\n")


def test_unexpected_columns_raise(tmp_path):
    source = tmp_path / "customers.csv"
    source.write_text("person_id,amount\n1,2.00\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Unexpected columns"):
        analysis.load_customers(source)


def test_real_file_reconciles_with_independent_csv_read(tmp_path):
    source = Path(__file__).with_name("customers.csv")
    if not source.exists():
        pytest.skip("customers.csv is not next to the tests")

    expected = {}
    with source.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            entry = expected.setdefault(
                row["country_code"],
                {"people": 0, "total": Decimal(0), "names": set()},
            )
            entry["people"] += 1
            entry["total"] += Decimal(row["amount"])
            entry["names"].add(row["family_name"])

    output = tmp_path / "result.json"
    analysis.main(source, output)
    assert json.loads(output.read_text(encoding="utf-8")) == {
        code: {
            "people": e["people"],
            "total": float(e["total"]),
            "family_names": len(e["names"]),
        }
        for code, e in expected.items()
    }
```
