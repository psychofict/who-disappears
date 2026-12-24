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
REAL_FILE = Path(__file__).resolve().parent / "customers.csv"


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
        "FR": {"people": 1, "total": 206.5, "family_names": 1},
        "KE": {"people": 1, "total": 442.0, "family_names": 1},
        "ZA": {"people": 3, "total": 837.5, "family_names": 3},
    }


def test_namibia_is_kept(run):
    result = run("1,Shikongo,Anna,NA,10005,10.50\n2,Lee,Bo,ZA,2000,1.00\n")
    assert set(result) == {"NA", "ZA"}
    assert result["NA"] == {"people": 1, "total": 10.5, "family_names": 1}


@pytest.mark.parametrize("name", ["Null", "NA", "None", "nan", "NULL"])
def test_names_that_look_missing_are_counted(run, name):
    result = run(f"1,{name},Anna,ZA,2000,1.00\n2,Lee,Bo,ZA,2000,2.00\n")
    assert result["ZA"] == {"people": 2, "total": 3.0, "family_names": 2}


def test_repeated_family_name_counts_once(run):
    result = run("1,Lee,Anna,ZA,2000,1.00\n2,Lee,Bo,ZA,2000,2.00\n")
    assert result["ZA"] == {"people": 2, "total": 3.0, "family_names": 1}


def test_blank_family_name_keeps_row_and_amount(run):
    result = run("1,,Anna,ZA,2000,1.00\n2,Lee,Bo,ZA,2000,2.00\n")
    assert result["ZA"] == {"people": 2, "total": 3.0, "family_names": 1}


def test_decimal_total_is_exact(run):
    result = run("1,Lee,Anna,ZA,2000,0.10\n2,Moyo,Bo,ZA,2000,0.20\n")
    assert result["ZA"]["total"] == 0.3


def test_quoted_comma_and_bom(run):
    result = run('1,"Lee, Jr",Anna,ZA,2000,5.00\n', encoding="utf-8-sig")
    assert result["ZA"] == {"people": 1, "total": 5.0, "family_names": 1}


def test_loading_preserves_text(tmp_path):
    source = tmp_path / "customers.csv"
    source.write_text(
        HEADER + "007,Müller,Zoë,DE,01067,5.00\n", encoding="utf-8"
    )
    row = analysis.load_customers(source).iloc[0].tolist()
    assert row == ["007", "Müller", "Zoë", "DE", "01067", "5.00"]


@pytest.mark.parametrize("amount", ["", "abc", "NaN", "Infinity"])
def test_invalid_amount_raises(run, amount):
    with pytest.raises(ValueError, match="Invalid amount"):
        run(f"1,Lee,Anna,ZA,2000,{amount}\n")


@pytest.mark.parametrize("code", ["", "za", "ZAF", " ZA"])
def test_invalid_country_raises(run, code):
    with pytest.raises(ValueError, match="Invalid country_code"):
        run(f"1,Lee,Anna,{code},2000,1.00\n")


def test_wrong_columns_raise(tmp_path):
    source = tmp_path / "customers.csv"
    source.write_text("person_id,amount\n1,2.00\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Expected columns"):
        analysis.load_customers(source)


def test_header_only_file(run):
    assert run("") == {}


@pytest.mark.skipif(not REAL_FILE.exists(), reason="customers.csv not found")
def test_real_file_reconciles_with_csv_module(tmp_path):
    """Recalculate the result without pandas and compare every country."""
    expected = {}
    with open(REAL_FILE, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            entry = expected.setdefault(
                row["country_code"],
                {"people": 0, "total": Decimal("0"), "names": set()},
            )
            entry["people"] += 1
            entry["total"] += Decimal(row["amount"])
            if row["family_name"]:
                entry["names"].add(row["family_name"])

    target = tmp_path / "result.json"
    analysis.main(REAL_FILE, target)
    result = json.loads(target.read_text(encoding="utf-8"))

    assert result == {
        code: {
            "people": entry["people"],
            "total": float(entry["total"]),
            "family_names": len(entry["names"]),
        }
        for code, entry in expected.items()
    }
