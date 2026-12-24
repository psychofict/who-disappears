# test_analysis.py
import pytest
import pandas as pd
import json
from analysis import analyze_customers
import os

@pytest.fixture(scope="module")
def setup_test_files():
    """Creates a dummy customers.csv file for testing."""
    data = {
        'person_id': [1, 2, 3, 4, 5, 6],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo', 'Weber'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire', 'Jane'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE', 'ZA'],
        'postcode': [6001, 2000, 8001, 13001, 40100, 7000],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00, 10.00]
    }
    df = pd.DataFrame(data)
    input_csv = "customers.csv"
    output_json = "result.json"

    # Write the input CSV
    df.to_csv(input_csv, index=False)
    yield
    # Clean up files after tests
    os.remove(input_csv)
    if os.path.exists(output_json):
        os.remove(output_json)

def test_analysis_correct_output(setup_test_files):
    """Tests if the analysis function produces the expected JSON output."""
    analyze_customers("customers.csv", "result.json")

    assert os.path.exists("result.json")

    with open("result.json", 'r') as f:
        result = json.load(f)

    # Expected calculations based on the setup data:
    # ZA: 4 people (1,2,3,6), Total Amount: 59.25+507.25+271.00+10.00 = 847.50, Family Names: Weber, Ncube, Lee (3)
    # FR: 1 person (4), Total Amount: 206.50, Family Names: Müller (1)
    # KE: 1 person (5), Total Amount: 442.00, Family Names: Moyo (1)

    expected_result = {
        "ZA": {"people": 4, "total": 847.50, "family_names": 3},
        "FR": {"people": 1, "total": 206.50, "family_names": 1},
        "KE": {"people": 1, "total": 442.00, "family_names": 1}
    }

    # Check if the actual result matches the expected result
    assert result == expected_result

def test_empty_input(setup_test_files):
    """Tests behavior when customers.csv is empty."""
    empty_data = {
        'person_id': [], 'family_name': [], 'given_name': [], 
        'country_code': [], 'postcode': [], 'amount': []
    }
    df = pd.DataFrame(empty_data)
    input_csv = "customers.csv"
    output_json = "result.json"

    # Write the empty input CSV (with headers)
    df.to_csv(input_csv, index=False)

    analyze_customers(input_csv, output_json)

    assert os.path.exists(output_json)
    with open(output_json, 'r') as f:
        result = json.load(f)
    
    # For an empty input, the result should be an empty object {}
    assert result == {}
