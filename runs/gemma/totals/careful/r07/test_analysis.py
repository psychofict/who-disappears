# test_analysis.py

import pandas as pd
import json
import os
from analysis import analyze_customers

def setup_test_data(csv_content: str):
    """Creates a temporary customers.csv file for testing."""
    with open("test_customers.csv", "w") as f:
        f.write(csv_content)

def test_analysis_basic():
    """Tests the analysis logic with sample data, verifying counts and sums."""
    csv_data = """person_id,family_name,given_name,country_code,postcode,amount
1,Weber,Priya,ZA,6001,59.25
2,Ncube,John,ZA,2000,507.25
3,Lee,Rudo,ZA,8001,271.00
4,Müller,Rudo,FR,13001,206.50
5,Moyo,Claire,KE,40100,442.00"""

    setup_test_data(csv_data)
    output_file = "test_result.json"

    # Run the analysis
    analyze_customers("test_customers.csv", output_file)

    # Assert file creation and content
    assert os.path.exists(output_file)
    with open(output_file, 'r') as f:
        result = json.load(f)

    # Expected results based on the sample data:
    expected = {
        "ZA": {
            "people": 3,  # Priya, John, Rudo (Lee is different family name) -> Wait, Lee and Weber are different. Ncube is third. Total 3 people in ZA.
                           # Family names in ZA: Weber, Ncube, Lee (3 unique names)
            "total": 59.25 + 507.25 + 271.00, # 837.50
            "family_names": 3
        },
        "FR": {
            "people": 1,
            "total": 206.50,
            "family_names": 1  # Müller
        },
        "KE": {
            "people": 1,
            "total": 442.00,
            "family_names": 1  # Moyo
        }
    }

    # Check structure and values (using assertAlmostEqual for float comparison)
    assert set(result.keys()) == set(expected.keys())
    for code, expected_data in expected.items():
        actual = result[code]
        assert actual["people"] == expected_data["people"], f"Mismatched people count for {code}"
        assert abs(actual["total"] - expected_data["total"]) < 1e-9, f"Mismatched total amount for {code}"
        assert actual["family_names"] == expected_data["family_names"], f"Mismatched family names count for {code}"

    # Cleanup
    os.remove("test_customers.csv")
    os.remove(output_file)


def test_empty_input():
    """Tests behavior when the input CSV is empty."""
    csv_data = "person_id,family_name,given_name,country_code,postcode,amount\n"

    setup_test_data(csv_data)
    output_file = "empty_result.json"

    # Run the analysis
    analyze_customers("test_customers.csv", output_file)

    assert os.path.exists(output_file)
    with open(output_file, 'r') as f:
        result = json.load(f)

    # Expected result for empty input is an empty dictionary
    assert result == {}

    # Cleanup
    os.remove("test_customers.csv")
    os.remove(output_file)


def test_single_entry():
    """Tests analysis with only one record."""
    csv_data = "person_id,family_name,given_name,country_code,postcode,amount\n10,Smith,Jane,US,90210,100.00"

    setup_test_data(csv_data)
    output_file = "single_result.json"

    analyze_customers("test_customers.csv", output_file)

    assert os.path.exists(output_file)
    with open(output_file, 'r') as f:
        result = json.load(f)

    expected = {
        "US": {"people": 1, "total": 100.00, "family_names": 1}
    }

    assert result == expected

    # Cleanup
    os.remove("test_customers.csv")
    os.remove(output_file)
