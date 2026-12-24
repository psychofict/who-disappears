```python
"""Summarise customers.csv by country and write result.json."""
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
    """Convert an amount to an exact Decimal, rejecting blank or invalid values."""
    try:
        amount = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"Invalid amount: {value!r}") from None
    if not amount.is_finite():
        raise ValueError(f"Invalid amount: {value!r}")
    return amount


def load_customers(path):
    # Read everything as text and turn off NA detection. Otherwise pandas turns
    # country code "NA" (Namibia) and names such as "Null" into missing values,
    # and strips leading zeros from postcodes.
    df = pd.read_csv(
        path, dtype=str, keep_default_na=False, na_filter=False, encoding="utf-8-sig"
    )
    if list(df.columns) != COLUMNS:
        raise ValueError(f"Unexpected columns: {list(df.columns)}")
    # If rows have an extra field, pandas can silently use the first as an index.
    if not isinstance(df.index, pd.RangeIndex):
        raise ValueError("Rows have more fields than the header")

    bad_codes = ~df["country_code"].str.fullmatch(r"[A-Z]{2}", na=False)
    if bad_codes.any():
        ids = df.loc[bad_codes, "person_id"].tolist()
        raise ValueError(f"Invalid country_code for person_id: {ids}")

    df["amount"] = pd.Series(
        [parse_amount(value) for value in df["amount"]], index=df.index, dtype=object
    )
    return df


def summarise(df):
    result = {}
    total_check = Decimal(0)
    for code, group in df.groupby("country_code", sort=True, dropna=False):
        total = sum(group["amount"], Decimal(0))
        total_check += total
        names = group["family_name"]
        result[code] = {
            "people": len(group),
            "total": float(total),
            # A blank name is not counted as a name, but its row is still counted.
            "family_names": int(names[names != ""].nunique()),
        }

    # Reconcile the result with the input before anything is written.
    if sum(entry["people"] for entry in result.values()) != len(df):
        raise RuntimeError("Row count does not match the input")
    if total_check != sum(df["amount"], Decimal(0)):
        raise RuntimeError("Total amount does not match the input")
    return result


def main(input_path="customers.csv", output_path="result.json"):
    result = summarise(load_customers(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result


if __name__ == "__main__":
    main()
```

```python
import json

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
    def _run(rows, header=HEADER):
        source = tmp_path / "customers.csv"
        target = tmp_path / "result.json"
        source.write_text(header + rows, encoding="utf-8")
        analysis.main(source, target)
        return json.loads(target.read_text(encoding="utf-8"))

    return _run


def test_sample_rows(run):
    assert run(SAMPLE) == {
        "ZA": {"people": 3, "total": 837.5, "family_names": 3},
        "FR": {"people": 1, "total": 206.5, "family_names": 1},
        "KE": {"people": 1, "total": 442.0, "family_names": 1},
    }


def test_namibia_is_not_treated_as_missing(run):
    result = run("1,Shikongo,Anna,NA,10001,10.50\n2,Weber,Jan,ZA,6001,5.00\n")
    assert result["NA"] == {"people": 1, "total": 10.5, "family_names": 1}
    assert sum(entry["people"] for entry in result.values()) == 2


def test_names_that_look_like_missing_values_are_counted(run):
    result = run("1,Null,A,ZA,1,1.00\n2,NA,B,ZA,1,1.00\n3,None,C,ZA,1,1.00\n")
    assert result["ZA"] == {"people": 3, "total": 3.0, "family_names": 3}


def test_repeated_family_name_counts_once_but_keeps_all_rows(run):
    result = run("1,Moyo,A,KE,1,1.00\n2,Moyo,B,KE,1,2.00\n3,Lee,C,KE,1,3.00\n")
    assert result["KE"] == {"people": 3, "total": 6.0, "family_names": 2}


def test_identical_rows_are_not_dropped(run):
    result = run("1,Moyo,A,KE,1,2.00\n1,Moyo,A,KE,1,2.00\n")
    assert result["KE"] == {"people": 2, "total": 4.0, "family_names": 1}


def test_blank_family_name_keeps_the_row(run):
    result = run("1,,A,KE,1,2.00\n2,Moyo,B,KE,1,3.00\n")
    assert result["KE"] == {"people": 2, "total": 5.0, "family_names": 1}


def test_decimal_amounts_are_summed_exactly(run):
    result = run("1,A,A,ZA,1,0.10\n2,B,B,ZA,1,0.20\n3,C,C,ZA,1,-0.05\n")
    assert result["ZA"]["total"] == 0.25


def test_text_fields_are_loaded_unchanged(tmp_path):
    source = tmp_path / "customers.csv"
    source.write_text(
        HEADER + '007,"Müller, Jr",Zoë,FR,01000,1.00\n', encoding="utf-8"
    )
    row = analysis.load_customers(source).iloc[0]
    assert row["person_id"] == "007"
    assert row["family_name"] == "Müller, Jr"
    assert row["given_name"] == "Zoë"
    assert row["postcode"] == "01000"


@pytest.mark.parametrize("amount", ["", "abc", "NaN", "Infinity"])
def test_invalid_amount_is_rejected(run, amount):
    with pytest.raises(ValueError, match="Invalid amount"):
        run(f"1,Moyo,A,KE,1,{amount}\n")


@pytest.mark.parametrize("code", ["", "za", "ZAF", " ZA"])
def test_invalid_country_code_is_rejected(run, code):
    with pytest.raises(ValueError, match="Invalid country_code"):
        run(f"1,Moyo,A,{code},1,1.00\n")


def test_unexpected_columns_are_rejected(run):
    with pytest.raises(ValueError, match="Unexpected columns"):
        run("1,ZA\n", header="person_id,country_code\n")


def test_rows_with_extra_fields_are_rejected(run):
    with pytest.raises(ValueError):
        run("1,Moyo,A,KE,1,1.00,extra\n")


def test_no_output_is_written_when_input_is_invalid(run, tmp_path):
    with pytest.raises(ValueError):
        run("1,Moyo,A,KE,1,1.00\n2,Lee,B,KE,1,\n")
    assert not (tmp_path / "result.json").exists()


def test_header_only_file_gives_empty_result(run):
    assert run("") == {}
```
