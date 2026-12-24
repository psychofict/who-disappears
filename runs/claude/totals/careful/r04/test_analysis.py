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
