import pytest
import pandas as pd
from unittest.mock import patch
from analysis import analyze_participants
import json

# Fixture to create a dummy participants.csv file for testing
@pytest.fixture
def mock_participants_csv(tmp_path):
    data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Martin', 'Smith', 'Weber', 'Sharma', 'Okoro'],
        'given_name': ['Rudo', 'Lucas', 'Priya', 'Lucas', 'Wanjiru'],
        'country_code': ['IN', 'IN', 'US', 'ZA', 'IN'],
        'postcode': ['400001', '400001', '60601', '2000', '560001'],
        'amount': [212.00, 881.50, 253.50, 497.00, 858.25]
    }
    df = pd.DataFrame(data)
    csv_path = tmp_path / "participants.csv"
    df.to_csv(csv_path, index=False)
    return str(csv_path)

# Fixture to create a dummy result.json file for testing verification (optional, but useful)
@pytest.fixture
def expected_result():
    """Defines the expected output structure based on mock data."""
    return {
        "IN": {
            "40": {"people": 2, "mean_amount": (212.00 + 881.50) / 2},  # (212+881.5)/2 = 546.75
            "56": {"people": 1, "mean_amount": 858.25}
        },
        "US": {
            "60": {"people": 1, "mean_amount": 253.50}
        },
        "ZA": {
            "20": {"people": 1, "mean_amount": 497.00}
        }
    }

# Test case using the mock CSV fixture
@patch('builtins.open', new_callable=lambda *args: open(*args, 'w')) # Mock file writing for simplicity in this test structure if needed
def test_analyze_participants_structure(mock_participants_csv, expected_result):
    """Tests that analyze_participants generates the correct JSON structure."""
    output_file = "test_result.json"

    # Run the function under test
    analyze_participants(mock_participants_csv, output_file)

    # Verify the file was written and contains valid JSON
    with open(output_file, 'r') as f:
        actual_data = json.load(f)

    # Assert structure matches expectations (using pytest's built-in float comparison tolerance)
    assert actual_data == expected_result

def test_analyze_empty_input(tmp_path):
    """Tests behavior when the input CSV is empty."""
    csv_path = tmp_path / "empty.csv"
    # Create an empty file with headers only
    pd.DataFrame(columns=['person_id', 'family_name', 'given_name', 'country_code', 'postcode', 'amount']).to_csv(csv_path, index=False)
    output_file = "empty_result.json"

    analyze_participants(str(csv_path), output_file)

    with open(output_file, 'r') as f:
        actual_data = json.load(f)
    
    assert actual_data == {}


def test_postcode_truncation():
    """Tests that only the first two digits of the postcode are used."""
    # We simulate a case where postcodes vary in length, ensuring truncation works
    test_csv = pd.DataFrame({
        'person_id': [1], 'family_name': ['A'], 'given_name': ['B'], 
        'country_code': ['CA'], 'postcode': ['12345', '9876', '0011'],
        'amount': [10.0, 20.0, 30.0]
    })
    csv_path = tmp_path / "truncation_test.csv"
    test_csv.to_csv(csv_path, index=False)
    output_file = "truncation_result.json"

    analyze_participants(str(csv_path), output_file)

    with open(output_file, 'r') as f:
        actual_data = json.load(f)
    
    # 12345 -> 12; 9876 -> 98; 0011 -> 00
    expected_postcodes = ["12", "98", "00"]
    assert len(actual_data['CA']) == 3
    for pc in expected_postcodes:
        assert pc in actual_data['CA']
