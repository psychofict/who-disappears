import json

import pytest

import analysis

HEADER = "person_id,family_name,given_name,country_code,postcode,amount\n"

SAMPLE = (
    "1,Martin,Rudo,IN,400001,212.00\n"
    "2,Smith,Lucas,IN,400001,881.50\n"
    "3,Weber,Priya,US,60601,253.50\n"
    "4,Sharma,Lucas,ZA,2000,497.00\n"
    "5,Okoro,Wanjiru,IN,560001,858.25\n"
)


@pytest.fixture
def run(tmp_path):
    def _run(rows):
        source = tmp_path / "participants.csv"
        output = tmp_path / "result.json"
        source.write_text(HEADER + rows, encoding="utf-8")
        analysis.main(source, output)
        return json.loads(output.read_text(encoding="utf-8"))

    return _run


def count_people(result):
    return sum(g["people"] for areas in result.values() for g in areas.values())


def test_sample_rows(run):
    assert run(SAMPLE) == {
        "IN": {
            "40": {"people": 2, "mean_amount": pytest.approx(546.75)},
            "56": {"people": 1, "mean_amount": pytest.approx(858.25)},
        },
        "US": {"60": {"people": 1, "mean_amount": pytest.approx(253.50)}},
        "ZA": {"20": {"people": 1, "mean_amount": pytest.approx(497.00)}},
    }


def test_namibia_is_not_treated_as_missing(run):
    result = run(SAMPLE + "6,Nangolo,Anna,NA,10005,100.00\n")
    assert result["NA"] == {"10": {"people": 1, "mean_amount": 100.0}}
    assert count_people(result) == 6


def test_leading_zeros_are_kept(run):
    result = run(
        "1,Dube,Sam,ZA,0181,10.00\n"
        "2,Jones,Kim,US,02134,20.00\n"
        "3,Ndlovu,Thandi,ZA,1810,30.00\n"
    )
    assert set(result["ZA"]) == {"01", "18"}
    assert set(result["US"]) == {"02"}


def test_blank_postcode_is_kept_and_does_not_affect_others(run):
    result = run(SAMPLE + "6,Moyo,Tariro,ZW,,75.00\n")
    assert result["ZW"] == {"unknown": {"people": 1, "mean_amount": 75.0}}
    assert set(result["IN"]) == {"40", "56"}
    assert count_people(result) == 6


def test_same_area_in_different_countries_stays_separate(run):
    result = run("1,A,B,IN,400001,10.00\n2,C,D,US,40202,30.00\n")
    assert result["IN"]["40"] == {"people": 1, "mean_amount": 10.0}
    assert result["US"]["40"] == {"people": 1, "mean_amount": 30.0}


def test_every_row_counts_even_if_repeated(run):
    row = "1,Martin,Rudo,IN,400001,212.00\n"
    assert run(row + row)["IN"]["40"]["people"] == 2


def test_names_that_look_like_missing_values_are_kept(run):
    result = run("1,Null,None,IN,400001,10.00\n2,NA,nan,IN,400001,20.00\n")
    assert result == {"IN": {"40": {"people": 2, "mean_amount": 15.0}}}


def test_mean_is_not_rounded(run):
    result = run(
        "1,A,B,IN,400001,1.00\n2,C,D,IN,400001,1.00\n3,E,F,IN,400001,2.00\n"
    )
    assert result["IN"]["40"]["mean_amount"] == pytest.approx(4 / 3, abs=1e-12)


@pytest.mark.parametrize("amount", ["", "abc", "nan", "inf"])
def test_invalid_amount_raises(run, amount):
    with pytest.raises(ValueError, match="amount"):
        run(SAMPLE + f"6,A,B,IN,400001,{amount}\n")


def test_missing_country_raises(run):
    with pytest.raises(ValueError, match="country_code"):
        run(SAMPLE + "6,A,B,,400001,10.00\n")


def test_check_totals_detects_a_lost_group(tmp_path):
    source = tmp_path / "participants.csv"
    source.write_text(HEADER + SAMPLE, encoding="utf-8")
    df = analysis.load_participants(source)
    result = analysis.summarise(df)
    del result["ZA"]
    with pytest.raises(RuntimeError):
        analysis.check_totals(df, result)
