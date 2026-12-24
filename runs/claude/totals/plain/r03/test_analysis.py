import json

import pytest

import analysis

HEADER = "person_id,family_name,given_name,country_code,postcode,amount\n"

SAMPLE_ROWS = (
    "1,Weber,Priya,ZA,6001,59.25\n"
    "2,Ncube,John,ZA,2000,507.25\n"
    "3,Lee,Rudo,ZA,8001,271.00\n"
    "4,Müller,Rudo,FR,13001,206.50\n"
    "5,Moyo,Claire,KE,40100,442.00\n"
)


@pytest.fixture
def run(tmp_path, monkeypatch):
    def _run(rows):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "customers.csv").write_text(HEADER + rows, encoding="utf-8")
        analysis.main()
        return json.loads((tmp_path / "result.json").read_text(encoding="utf-8"))

    return _run


def test_sample_rows(run):
    assert run(SAMPLE_ROWS) == {
        "ZA": {"people": 3, "total": 837.5, "family_names": 3},
        "FR": {"people": 1, "total": 206.5, "family_names": 1},
        "KE": {"people": 1, "total": 442.0, "family_names": 1},
    }


def test_repeated_family_name_counted_once(run):
    result = run(
        "1,Moyo,Claire,KE,40100,10.00\n"
        "2,Moyo,John,KE,40100,20.00\n"
        "3,Lee,Rudo,KE,40100,30.00\n"
    )
    assert result == {"KE": {"people": 3, "total": 60.0, "family_names": 2}}


def test_namibia_is_not_treated_as_missing(run):
    result = run(
        "1,Moyo,Claire,NA,10001,10.00\n"
        "2,Lee,John,NA,10001,20.50\n"
    )
    assert result == {"NA": {"people": 2, "total": 30.5, "family_names": 2}}


@pytest.mark.parametrize("name", ["Null", "NA", "None", "nan"])
def test_family_names_that_look_like_missing_values(run, name):
    result = run(f"1,{name},Claire,ZA,2000,10.00\n")
    assert result["ZA"]["family_names"] == 1


def test_empty_cells_still_count_the_person(run):
    result = run(
        "1,,Claire,ZA,2000,10.00\n"
        "2,Lee,John,ZA,2000,\n"
    )
    assert result == {"ZA": {"people": 2, "total": 10.0, "family_names": 1}}


def test_total_is_rounded_to_cents(run):
    result = run(
        "1,Moyo,Claire,ZA,2000,0.10\n"
        "2,Lee,John,ZA,2000,0.20\n"
    )
    assert result["ZA"]["total"] == 0.3


def test_header_only_file_gives_empty_object(run):
    assert run("") == {}
