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
    def _run(rows):
        source = tmp_path / "customers.csv"
        target = tmp_path / "result.json"
        source.write_text(HEADER + rows, encoding="utf-8")
        analysis.main(source, target)
        return json.loads(target.read_text(encoding="utf-8"))

    return _run


def test_sample_rows(run):
    assert run(SAMPLE) == {
        "ZA": {"people": 3, "total": 837.5, "family_names": 3},
        "FR": {"people": 1, "total": 206.5, "family_names": 1},
        "KE": {"people": 1, "total": 442.0, "family_names": 1},
    }


def test_repeated_family_name_counted_once_per_country(run):
    result = run(
        "1,Moyo,Claire,KE,40100,10.00\n"
        "2,Moyo,John,KE,40100,20.00\n"
        "3,Moyo,Rudo,ZA,2000,5.00\n"
    )
    assert result["KE"] == {"people": 2, "total": 30.0, "family_names": 1}
    assert result["ZA"] == {"people": 1, "total": 5.0, "family_names": 1}


def test_namibia_is_not_treated_as_missing(run):
    result = run("1,Shikongo,Anna,NA,10001,12.50\n")
    assert result == {"NA": {"people": 1, "total": 12.5, "family_names": 1}}


def test_family_names_that_look_like_missing_values(run):
    result = run(
        "1,Null,Anna,ZA,2000,1.00\n"
        "2,NA,John,ZA,2000,2.00\n"
        "3,None,Rudo,ZA,2000,3.00\n"
    )
    assert result["ZA"] == {"people": 3, "total": 6.0, "family_names": 3}


def test_empty_family_name_and_amount(run):
    result = run(
        "1,,Anna,ZA,2000,1.00\n"
        "2,Lee,John,ZA,2000,\n"
    )
    assert result["ZA"] == {"people": 2, "total": 1.0, "family_names": 1}


def test_total_is_rounded_to_cents(run):
    result = run(
        "1,Lee,Anna,ZA,2000,0.10\n"
        "2,Moyo,John,ZA,2000,0.20\n"
    )
    assert result["ZA"]["total"] == 0.3


def test_postcode_keeps_leading_zeros(tmp_path):
    source = tmp_path / "customers.csv"
    source.write_text(HEADER + "1,Lee,Anna,FR,01000,1.00\n", encoding="utf-8")
    df = analysis.load_customers(source)
    assert df.loc[0, "postcode"] == "01000"


def test_no_rows_gives_empty_object(run):
    assert run("") == {}
