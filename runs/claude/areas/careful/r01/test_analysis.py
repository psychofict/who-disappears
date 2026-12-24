import csv
import json
import math
from collections import defaultdict
from pathlib import Path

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
REAL_FILE = Path(__file__).with_name("participants.csv")


def run(tmp_path, rows):
    source = tmp_path / "participants.csv"
    output = tmp_path / "result.json"
    source.write_text(HEADER + rows, encoding="utf-8")
    analysis.main(source, output)
    return json.loads(output.read_text(encoding="utf-8"))


def assert_matches_source(source, result):
    """Recalculate every group with the csv module, independently of pandas."""
    expected = defaultdict(list)
    with open(source, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key = (row["country_code"].strip(), row["postcode"].strip()[:2])
            expected[key].append(float(row["amount"]))

    actual = {
        (country, area): group
        for country, areas in result.items()
        for area, group in areas.items()
    }
    assert actual.keys() == expected.keys()
    for key, amounts in expected.items():
        assert actual[key]["people"] == len(amounts)
        assert actual[key]["mean_amount"] == pytest.approx(
            math.fsum(amounts) / len(amounts)
        )


def test_sample_rows(tmp_path):
    assert run(tmp_path, SAMPLE) == {
        "IN": {
            "40": {"people": 2, "mean_amount": 546.75},
            "56": {"people": 1, "mean_amount": 858.25},
        },
        "US": {"60": {"people": 1, "mean_amount": 253.5}},
        "ZA": {"20": {"people": 1, "mean_amount": 497.0}},
    }


def test_namibia_is_not_treated_as_missing(tmp_path):
    result = run(tmp_path, "1,Shikongo,Ndapewa,NA,10005,100.00\n")
    assert result == {"NA": {"10": {"people": 1, "mean_amount": 100.0}}}


def test_leading_zeros_are_kept(tmp_path):
    result = run(
        tmp_path,
        "1,Smith,Ana,US,02139,10.00\n2,Weber,Tom,US,21390,30.00\n",
    )
    assert result["US"] == {
        "02": {"people": 1, "mean_amount": 10.0},
        "21": {"people": 1, "mean_amount": 30.0},
    }


def test_alphanumeric_postcode_is_kept(tmp_path):
    result = run(tmp_path, "1,Smith,Ana,GB,SW1A 1AA,10.00\n")
    assert result == {"GB": {"SW": {"people": 1, "mean_amount": 10.0}}}


def test_same_area_in_two_countries_stays_separate(tmp_path):
    result = run(
        tmp_path,
        "1,Smith,Ana,US,20001,10.00\n2,Dube,Sipho,ZA,2000,30.00\n",
    )
    assert result["US"]["20"] == {"people": 1, "mean_amount": 10.0}
    assert result["ZA"]["20"] == {"people": 1, "mean_amount": 30.0}


def test_every_row_is_counted_even_with_repeated_id(tmp_path):
    result = run(
        tmp_path,
        "1,Smith,Ana,US,60601,10.00\n1,Smith,Ana,US,60601,10.00\n",
    )
    assert result["US"]["60"]["people"] == 2


def test_mean_is_not_rounded(tmp_path):
    result = run(
        tmp_path,
        "1,A,A,US,60601,1.00\n2,B,B,US,60601,1.00\n3,C,C,US,60601,2.00\n",
    )
    assert result["US"]["60"]["mean_amount"] == pytest.approx(4 / 3, rel=1e-12)


@pytest.mark.parametrize(
    "row, column",
    [
        ("7,Smith,Ana,,60601,10.00\n", "country_code"),
        ("7,Smith,Ana,US,,10.00\n", "postcode"),
        ("7,Smith,Ana,US,6,10.00\n", "postcode"),
        ("7,Smith,Ana,US,60601,\n", "amount"),
        ("7,Smith,Ana,US,60601,abc\n", "amount"),
        ("7,Smith,Ana,US,60601,inf\n", "amount"),
        ("7,Smith,Ana,US,60601\n", "amount"),
    ],
)
def test_unusable_row_raises_and_names_the_person(tmp_path, row, column):
    with pytest.raises(ValueError, match=rf"{column}.*'7'"):
        run(tmp_path, SAMPLE + row)
    assert not (tmp_path / "result.json").exists()


@pytest.mark.parametrize(
    "field, value, message",
    [("people", 1, "rows"), ("mean_amount", 1.0, "amount")],
)
def test_check_totals_detects_lost_or_changed_data(
    tmp_path, field, value, message
):
    source = tmp_path / "participants.csv"
    source.write_text(HEADER + SAMPLE, encoding="utf-8")
    df = analysis.load(source)
    result = analysis.summarise(df)
    result["IN"]["40"][field] = value
    with pytest.raises(ValueError, match=message):
        analysis.check_totals(df, result)


@pytest.mark.skipif(not REAL_FILE.exists(), reason="participants.csv not found")
def test_real_file_matches_independent_calculation(tmp_path):
    output = tmp_path / "result.json"
    analysis.main(REAL_FILE, output)
    result = json.loads(output.read_text(encoding="utf-8"))
    assert_matches_source(REAL_FILE, result)
