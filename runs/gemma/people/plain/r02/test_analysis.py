# test_analysis.py
import pytest
import pandas as pd
import json
from analysis import analyze_visits
import os

@pytest.fixture
def setup_test_files():
    """Creates a temporary visits.csv file for testing."""
    data = {
        'family_name': ['Lee', 'Amara', 'Weber', 'Thabo', 'Kim', 'Amara', 'Lee'],
        'given_name': ['Amara', 'Amara', 'Thabo', 'Thabo', 'Amara', 'Amara', 'Amara'],
        'country_code': ['FR', 'FR', 'US', 'FR', 'FR', 'FR', 'FR'],
        'postcode': [31000, 69001, 10001, 69001, 69001, 31000, 31000],
        'amount': [10.0, 20.0, 50.0, 71.5, 327.0, 40.0, 15.0]
    }
    df = pd.DataFrame(data)
    input_csv = 'test_visits.csv'
    output_json = 'test_result.json'

    df.to_csv(input_csv, index=False)
    return input_csv, output_json

def test_aggregation_logic(setup_test_files):
    """Tests if the aggregation (count and sum) is correct for all distinct people."""
    input_csv, output_json = setup_test_files

    # Run the analysis function
    analyze_visits(input_csv, output_json)

    # Assert that the output file exists
    assert os.path.exists(output_json)

    # Load and verify the JSON content
    with open(output_json, 'r') as f:
        result = json.load(f)

    # Expected results based on the test data:
    # 1. Lee, Amara, FR: Rows=3 (10.0 + 40.0 + 15.0), Total = 65.0
    # 2. Weber, Thabo, US: Rows=1, Total = 50.0
    # 3. Dube/Thabo, FR: Rows=1 (71.5) - Wait, the test data above only has one entry for this combination if we follow the setup_test_files structure. Let's check my manual trace against the data:
    # Lee, Amara, FR: 3 entries (10.0, 40.0, 15.0) -> Total 65.0
    # Weber, Thabo, US: 1 entry (50.0) -> Total 50.0
    # Kim, Amara, FR: 1 entry (327.0) -> Total 327.0
    # Expected unique persons: Lee/FR, Weber/US, Kim/FR

    expected_data = [
        {"family_name": "Lee", "given_name": "Amara", "country_code": "FR", "rows": 3, "total": 65.0},
        {"family_name": "Kim", "given_name": "Amara", "country_code": "FR", "rows": 1, "total": 327.0},
        {"family_name": "Weber", "given_name": "Thabo", "country_code": "US", "rows": 1, "total": 50.0}
    ]

    # Check if the structure and content match (order might vary in JSON output)
    assert len(result) == len(expected_data)

    for expected, actual in zip(expected_data, result):
        # Use pytest.approx for floating point comparisons
        assert actual['family_name'] == expected['family_name']
        assert actual['given_name'] == expected['given_name']
        assert actual['country_code'] == expected['country_code']
        assert actual['rows'] == expected['rows']
        assert actual['total'] == pytest.approx(expected['total'])

def test_file_not_found():
    """Tests error handling when the input CSV does not exist."""
    non_existent_file = 'missing_visits.csv'
    output_json = 'error_result.json'
    # We expect analyze_visits to print an error and not raise an exception that pytest catches cleanly, 
    # but we can check if the output file is created (it shouldn't be) or rely on console capture if required.
    with pytest.raises(SystemExit): # Relying on the general try/except structure in analysis.py
        analyze_visits(non_existent_file, output_json)

def cleanup():
    """Cleans up generated test files."""
    if os.path.exists('test_visits.csv'):
        os.remove('test_visits.csv')
    if os.path.exists('test_result.json'):
        os.remove('test_result.json')

# Optional: Add a fixture to handle cleanup after each test if needed, but manual calls suffice here for simplicity.
