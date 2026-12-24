```python
"""Summarise customers.csv by country and write result.json."""
import json
from decimal import Decimal, InvalidOperation

import pandas as pd

INPUT_FILE = "customers.csv"
OUTPUT_FILE = "result.json"
REQUIRED = ["country_code", "family_name", "amount"]


def load_customers(path):
    # Read everything as text and turn off missing-value detection. Otherwise
    # pandas turns the country code "NA" (Namibia) and family names such as
    # "Null" or "NA" into missing values, and strips leading zeros in postcodes.
    return pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        na_filter=False,
        encoding="utf-8-sig",
    )


def parse_amount(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        raise ValueError(f"Invalid amount: {text!r}") from None
    if not value.is_finite():
        raise ValueError(f"Invalid amount: {text!r}")
    return value


def summarise(df):
    missing = [column for column in REQUIRED if column not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    # Stop on incomplete records instead of silently dropping them.
    for column in REQUIRED:
        blank = df[column].str.strip() == ""
        if blank.any():
            raise ValueError(f"{int(blank.sum())} row(s) have a blank {column}")

    # Decimal keeps sums exact; convert to float only for the JSON output.
    amounts = df["amount"].map(parse_amount)
    data = df.assign(amount=amounts)

    result = {}
    grand_total = Decimal(0)
    for code, group in data.groupby("country_code", dropna=False):
        total = sum(group["amount"], Decimal(0))
        grand_total += total
        result[code] = {
            "people": len(group),
            "total": float(total),
            "family_names": int(group["family_name"].nunique(dropna=False)),
        }

    # Reconcile the result with the input.
    if sum(entry["people"] for entry in result.values()) != len(df):
        raise RuntimeError("Row count in result does not match the input")
    if grand_total != sum(amounts, Decimal(0)):
        raise RuntimeError("Total amount in result does not match the input")

    return result


def main(input_path=INPUT_FILE, output_path=OUTPUT_FILE):
    result = summarise(load_customers(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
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
    def _run(rows, encoding="utf-8"):
        source = tmp_path / "customers.csv"
        target = tmp_path / "result.json"
        source.write_text(HEADER + rows, encoding=encoding)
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
    result = run(SAMPLE + "6,Shikongo,Anna,NA,10001,100.50\n")
    assert result["NA"] == {"people": 1, "total": 100.5, "family_names": 1}
    assert sum(entry["people"] for entry in result.values()) == 6


@pytest.mark.parametrize("name", ["Null", "null", "NA", "None", "nan", "NaN"])
def test_family_names_that_look_missing_are_counted(run, name):
    result = run(f"1,{name},Ana,ZA,2000,1.00\n2,Lee,Ben,ZA,2000,2.00\n")
    assert result == {"ZA": {"people": 2, "total": 3.0, "family_names": 2}}


def test_repeated_family_name_counts_once_but_keeps_all_rows(run):
    result = run("1,Lee,Ana,ZA,2000,10.00\n2,Lee,Ben,ZA,2000,10.00\n")
    assert result == {"ZA": {"people": 2, "total": 20.0, "family_names": 1}}


def test_decimal_amounts_are_summed_exactly(run):
    result = run("1,A,X,ZA,1,0.10\n2,B,Y,ZA,1,0.20\n")
    assert result["ZA"]["total"] == 0.3


def test_negative_and_zero_amounts_are_kept(run):
    result = run("1,A,X,ZA,1,-5.50\n2,B,Y,ZA,1,0.00\n")
    assert result == {"ZA": {"people": 2, "total": -5.5, "family_names": 2}}


def test_loading_preserves_text_values(tmp_path):
    source = tmp_path / "customers.csv"
    source.write_text(
        HEADER + '0001,"Müller, Jr",Null,NA,01001,5.00\n', encoding="utf-8"
    )
    df = analysis.load_customers(source)
    assert df.iloc[0].to_dict() == {
        "person_id": "0001",
        "family_name": "Müller, Jr",
        "given_name": "Null",
        "country_code": "NA",
        "postcode": "01001",
        "amount": "5.00",
    }


def test_utf8_bom_is_accepted(run):
    assert run(SAMPLE, encoding="utf-8-sig")["ZA"]["people"] == 3


@pytest.mark.parametrize(
    "row",
    [
        "1,Lee,Ana,,2000,1.00\n",
        "1,,Ana,ZA,2000,1.00\n",
        "1,Lee,Ana,ZA,2000,\n",
        "1,Lee,Ana,ZA,2000,abc\n",
        "1,Lee,Ana,ZA,2000,NaN\n",
    ],
)
def test_incomplete_or_invalid_records_raise(run, row):
    with pytest.raises(ValueError):
        run(row)


def test_header_only_file_gives_empty_result(run):
    assert run("") == {}
```
