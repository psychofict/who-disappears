import json

import pytest

import analysis

HEADER = "person_id,family_name,given_name,country_code,postcode,amount\n"


@pytest.fixture
def run(tmp_path):
    def _run(rows):
        source = tmp_path / "participants.csv"
        target = tmp_path / "result.json"
        source.write_text(
            HEADER + "".join(row + "\n" for row in rows), encoding="utf-8"
        )
        analysis.main(source, target)
        return json.loads(target.read_text(encoding="utf-8"))

    return _run


def test_sample_rows(run):
    result = run([
        "1,Martin,Rudo,IN,400001,212.00",
        "2,Smith,Lucas,IN,400001,881.50",
        "3,Weber,Priya,US,60601,253.50",
        "4,Sharma,Lucas,ZA,2000,497.00",
        "5,Okoro,Wanjiru,IN,560001,858.25",
    ])
    assert result == {
        "IN": {
            "40": {"people": 2, "mean_amount": pytest.approx(546.75)},
            "56": {"people": 1, "mean_amount": pytest.approx(858.25)},
        },
        "US": {"60": {"people": 1, "mean_amount": pytest.approx(253.50)}},
        "ZA": {"20": {"people": 1, "mean_amount": pytest.approx(497.00)}},
    }


def test_different_postcodes_in_same_area_are_combined(run):
    result = run([
        "1,A,B,IN,400001,100",
        "2,C,D,IN,400099,300",
    ])
    assert result == {
        "IN": {"40": {"people": 2, "mean_amount": pytest.approx(200)}}
    }


def test_same_area_in_different_countries_stays_separate(run):
    result = run([
        "1,A,B,US,20001,100",
        "2,C,D,ZA,2000,300",
    ])
    assert result["US"]["20"] == {"people": 1, "mean_amount": 100}
    assert result["ZA"]["20"] == {"people": 1, "mean_amount": 300}


def test_leading_zeros_are_kept(run):
    result = run([
        "1,A,B,ZA,0002,100",
        "2,C,D,US,02139,200",
    ])
    assert list(result["ZA"]) == ["00"]
    assert list(result["US"]) == ["02"]


def test_namibia_is_not_treated_as_missing(run):
    result = run(["1,A,B,NA,10005,150"])
    assert result == {"NA": {"10": {"people": 1, "mean_amount": 150}}}


def test_alphanumeric_postcodes(run):
    result = run(["1,A,B,GB,SW1A 1AA,75"])
    assert list(result["GB"]) == ["SW"]


def test_blank_amount_counts_as_person_but_not_in_mean(run):
    result = run([
        "1,A,B,IN,400001,100",
        "2,C,D,IN,400001,",
    ])
    assert result["IN"]["40"] == {"people": 2, "mean_amount": 100}


def test_all_blank_amounts_give_null_mean(run):
    result = run(["1,A,B,IN,400001,"])
    assert result["IN"]["40"] == {"people": 1, "mean_amount": None}


def test_blank_postcode_is_kept_under_empty_key(run):
    result = run(["1,A,B,IN,,100"])
    assert result == {"IN": {"": {"people": 1, "mean_amount": 100}}}


def test_header_only_file_gives_empty_object(run):
    assert run([]) == {}
