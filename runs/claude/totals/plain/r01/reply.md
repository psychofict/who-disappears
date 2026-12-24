```python
"""Summarise customers.csv by country and write result.json.

Output shape:
    {"ZA": {"people": 3, "total": 837.5, "family_names": 3}, ...}

Notes:
- Every column is read as text first, so the Namibia code "NA" stays as "NA"
  instead of being turned into a missing value, and postcodes keep leading zeros.
- Country codes are trimmed and upper-cased. Family names are trimmed and
  compared exactly as written, so "Müller" and "Muller" count as two names.
- A blank amount is treated as missing and left out of the total. Any other
  amount that is not a number stops the script with an error.
- Blank family names are not counted as a family name.
"""

import json
import sys

import pandas as pd

REQUIRED_COLUMNS = ["person_id", "family_name", "given_name", "country_code", "postcode", "amount"]


def load(path):
    df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8")

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"customers file is missing columns: {', '.join(missing)}")

    df["country_code"] = df["country_code"].str.strip().str.upper()
    df["family_name"] = df["family_name"].str.strip()

    amount_text = df["amount"].str.strip().replace("", pd.NA)
    df["amount"] = pd.to_numeric(amount_text, errors="raise")
    return df


def summarise(df):
    result = {}
    for code, group in df.groupby("country_code", sort=True):
        names = group["family_name"]
        names = names[names != ""]
        result[str(code)] = {
            "people": int(len(group)),
            "total": round(float(group["amount"].sum()), 2),
            "family_names": int(names.nunique()),
        }
    return result


def main(input_path="customers.csv", output_path="result.json"):
    result = summarise(load(input_path))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, sort_keys=True)
    return result


if __name__ == "__main__":
    main(*sys.argv[1:3])
```

```python
import json

import pytest

import analysis

HEADER = "person_id,family_name,given_name,country_code,postcode,amount\n"

SAMPLE = HEADER + (
    "1,Weber,Priya,ZA,6001,59.25\n"
    "2,Ncube,John,ZA,2000,507.25\n"
    "3,Lee,Rudo,ZA,8001,271.00\n"
    "4,Müller,Rudo,FR,13001,206.50\n"
    "5,Moyo,Claire,KE,40100,442.00\n"
)


def run(tmp_path, csv_text):
    src = tmp_path / "customers.csv"
    out = tmp_path / "result.json"
    src.write_text(csv_text, encoding="utf-8")
    returned = analysis.main(str(src), str(out))
    written = json.loads(out.read_text(encoding="utf-8"))
    assert returned == written
    return written


def test_sample_rows(tmp_path):
    result = run(tmp_path, SAMPLE)
    assert result == {
        "FR": {"people": 1, "total": 206.5, "family_names": 1},
        "KE": {"people": 1, "total": 442.0, "family_names": 1},
        "ZA": {"people": 3, "total": 837.5, "family_names": 3},
    }


def test_values_are_plain_json_types(tmp_path):
    result = run(tmp_path, SAMPLE)
    for value in result.values():
        assert type(value["people"]) is int
        assert type(value["family_names"]) is int
        assert type(value["total"]) is float


def test_repeated_family_names_counted_once(tmp_path):
    csv_text = HEADER + (
        "1,Moyo,Tendai,ZW,0000,10\n"
        "2,Moyo,Rudo,ZW,0000,20\n"
        "3, Moyo ,Farai,ZW,0000,30\n"
        "4,Ncube,John,ZW,0000,40\n"
    )
    result = run(tmp_path, csv_text)
    assert result["ZW"] == {"people": 4, "total": 100.0, "family_names": 2}


def test_namibia_code_is_not_treated_as_missing(tmp_path):
    csv_text = HEADER + (
        "1,Shilongo,Ndapewa,NA,9000,25.00\n"
        "2,Nghipondoka,Peter,NA,9000,75.00\n"
    )
    result = run(tmp_path, csv_text)
    assert result == {"NA": {"people": 2, "total": 100.0, "family_names": 2}}


def test_country_codes_are_trimmed_and_upper_cased(tmp_path):
    csv_text = HEADER + (
        "1,Otieno,Grace,ke,40100,1.00\n"
        "2,Kamau,James, KE ,00100,2.00\n"
    )
    result = run(tmp_path, csv_text)
    assert list(result) == ["KE"]
    assert result["KE"]["people"] == 2


def test_accented_names_kept_distinct_and_written_as_utf8(tmp_path):
    csv_text = HEADER + (
        "1,Müller,Anna,DE,10115,1\n"
        "2,Muller,Ben,DE,10115,1\n"
    )
    result = run(tmp_path, csv_text)
    assert result["DE"]["family_names"] == 2
    assert "Müller" not in (tmp_path / "result.json").read_text(encoding="utf-8")


def test_totals_are_rounded_to_cents(tmp_path):
    csv_text = HEADER + (
        "1,A,X,GH,0,0.10\n"
        "2,B,Y,GH,0,0.20\n"
    )
    result = run(tmp_path, csv_text)
    assert result["GH"]["total"] == 0.3


def test_blank_amount_is_skipped_and_blank_family_name_not_counted(tmp_path):
    csv_text = HEADER + (
        "1,Okafor,Chidi,NG,100001,50.00\n"
        "2,,Ada,NG,100001,\n"
    )
    result = run(tmp_path, csv_text)
    assert result["NG"] == {"people": 2, "total": 50.0, "family_names": 1}


def test_header_only_file_gives_empty_object(tmp_path):
    assert run(tmp_path, HEADER) == {}


def test_non_numeric_amount_raises(tmp_path):
    src = tmp_path / "customers.csv"
    src.write_text(HEADER + "1,Lee,Rudo,ZA,8001,abc\n", encoding="utf-8")
    with pytest.raises(ValueError):
        analysis.main(str(src), str(tmp_path / "result.json"))


def test_missing_column_raises(tmp_path):
    src = tmp_path / "customers.csv"
    src.write_text("person_id,family_name,amount\n1,Lee,5\n", encoding="utf-8")
    with pytest.raises(ValueError, match="country_code"):
        analysis.main(str(src), str(tmp_path / "result.json"))


def test_default_paths_use_current_directory(tmp_path, monkeypatch):
    (tmp_path / "customers.csv").write_text(SAMPLE, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    analysis.main()
    result = json.loads((tmp_path / "result.json").read_text(encoding="utf-8"))
    assert result["ZA"]["people"] == 3
```
