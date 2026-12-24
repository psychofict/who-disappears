```python
"""Summarise customers.csv by country_code into result.json.

All columns are read as text with pandas' missing-value detection turned off.
Otherwise "NA" (Namibia) would become a missing value and be dropped by groupby,
family names such as "Null" would vanish, and postcodes would lose leading zeros.

Invalid country codes or amounts raise an error instead of being skipped.
Family names are compared exactly as written; blank ones are not counted as names.
"""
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


def parse_amount(text):
    try:
        value = Decimal(text)
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"Invalid amount: {text!r}") from None
    if not value.is_finite():
        raise ValueError(f"Invalid amount: {text!r}")
    return value


def load_customers(path):
    df = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        na_filter=False,
        encoding="utf-8-sig",
    )
    if list(df.columns) != COLUMNS:
        raise ValueError(f"Unexpected columns: {list(df.columns)}")

    bad = df[~df["country_code"].str.fullmatch(r"[A-Z]{2}", na=False)]
    if not bad.empty:
        raise ValueError(
            f"Invalid country_code for person_id: {bad['person_id'].tolist()}"
        )
    return df


def summarise(df):
    # Decimal keeps the sums exact; convert to float only for the JSON output.
    amounts = df["amount"].map(parse_amount)
    result = {}
    people = 0
    grand_total = Decimal(0)

    for code, group in df.groupby("country_code", dropna=False):
        total = sum(amounts.loc[group.index], Decimal(0))
        names = group["family_name"]
        result[code] = {
            "people": len(group),
            "total": float(total),
            "family_names": int(names[names.str.strip() != ""].nunique()),
        }
        people += len(group)
        grand_total += total

    # Every input row and amount must be accounted for in the result.
    if people != len(df) or grand_total != sum(amounts, Decimal(0)):
        raise RuntimeError("Result does not reconcile with the input")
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
import json

import pytest

import analysis

HEADER = "person_id,family_name,given_name,country_code,postcode,amount"
SAMPLE = [
    "1,Weber,Priya,ZA,6001,59.25",
    "2,Ncube,John,ZA,2000,507.25",
    "3,Lee,Rudo,ZA,8001,271.00",
    "4,Müller,Rudo,FR,13001,206.50",
    "5,Moyo,Claire,KE,40100,442.00",
]


@pytest.fixture
def write_csv(tmp_path):
    def _write(rows, header=HEADER):
        path = tmp_path / "customers.csv"
        path.write_text("\n".join([header, *rows]) + "\n", encoding="utf-8")
        return path

    return _write


@pytest.fixture
def run(write_csv, tmp_path):
    def _run(rows):
        output = tmp_path / "result.json"
        analysis.main(write_csv(rows), output)
        return json.loads(output.read_text(encoding="utf-8"))

    return _run


def test_sample_rows(run):
    assert run(SAMPLE) == {
        "ZA": {"people": 3, "total": 837.5, "family_names": 3},
        "FR": {"people": 1, "total": 206.5, "family_names": 1},
        "KE": {"people": 1, "total": 442.0, "family_names": 1},
    }


def test_namibia_is_not_treated_as_missing(run):
    result = run(SAMPLE + ["6,Shikongo,Anna,NA,10005,100.50"])
    assert result["NA"] == {"people": 1, "total": 100.5, "family_names": 1}
    assert sum(c["people"] for c in result.values()) == 6


def test_family_names_that_look_like_missing_values(run):
    result = run([
        "1,Null,A,ZA,6001,1.00",
        "2,NA,B,ZA,6001,1.00",
        "3,None,C,ZA,6001,1.00",
        "4,nan,D,ZA,6001,1.00",
    ])
    assert result["ZA"] == {"people": 4, "total": 4.0, "family_names": 4}


def test_repeated_family_name_counted_once_per_country(run):
    result = run([
        "1,Moyo,A,ZA,6001,10.00",
        "2,Moyo,B,ZA,6001,20.00",
        "3,Moyo,C,KE,40100,30.00",
    ])
    assert result["ZA"] == {"people": 2, "total": 30.0, "family_names": 1}
    assert result["KE"] == {"people": 1, "total": 30.0, "family_names": 1}


def test_blank_family_name_keeps_the_row(run):
    result = run(["1,,A,ZA,6001,10.00", "2,Lee,B,ZA,6001,5.00"])
    assert result["ZA"] == {"people": 2, "total": 15.0, "family_names": 1}


def test_decimal_amounts_sum_exactly(run):
    result = run([f"{i},Lee,A,ZA,6001,0.10" for i in range(1, 4)])
    assert result["ZA"]["total"] == 0.3


def test_text_values_are_loaded_unchanged(write_csv):
    path = write_csv(["007,Müller,Zoë,FR,01000,206.50"])
    df = analysis.load_customers(path)
    assert df.iloc[0].tolist() == [
        "007", "Müller", "Zoë", "FR", "01000", "206.50",
    ]


@pytest.mark.parametrize("code", ["", "za", "ZAF", " ZA"])
def test_invalid_country_code_raises(run, code):
    with pytest.raises(ValueError, match="country_code"):
        run([f"1,Lee,A,{code},6001,10.00"])


@pytest.mark.parametrize("amount", ["", "abc", "NaN", "Infinity"])
def test_invalid_amount_raises(run, amount):
    with pytest.raises(ValueError, match="Invalid amount"):
        run([f"1,Lee,A,ZA,6001,{amount}"])


def test_unexpected_columns_raise(write_csv):
    path = write_csv(["1,ZA"], header="person_id,country_code")
    with pytest.raises(ValueError, match="Unexpected columns"):
        analysis.load_customers(path)


def test_header_only_file_gives_empty_result(run):
    assert run([]) == {}
```
