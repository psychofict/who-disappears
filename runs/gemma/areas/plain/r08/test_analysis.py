import pytest
import pandas as pd
import json
from analysis import analyze_participants
import os

# Fixtures for testing setup
@pytest.fixture(scope="module")
def sample_data():
    """Provides sample data content for participants.csv."""
    return {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Martin', 'Smith', 'Weber', 'Sharma', 'Okoro'],
        'given_name': ['Rudo', 'Lucas', 'Priya', 'Lucas', 'Wanjiru'],
        'country_code': ['IN', 'IN', 'US', 'ZA', 'IN'],
        'postcode': ['400001', '400001', '60601', '2000', '560001'],
        'amount': [212.00, 881.50, 253.50, 497.00, 858.25]
    }

@pytest.fixture(scope="module")
def setup_files(sample_data):
    """Creates the necessary CSV file before tests run."""
    csv_path = 'test_participants.csv'
    df = pd.DataFrame(sample_data)
    df.to_csv(csv_path, index=False)
    return csv_path

def test_analysis_output_structure(setup_files):
    """Tests if the output JSON has the correct structure."""
    analyze_participants(input_csv='test_participants.csv', output_json='test_result.json')

    assert os.path.exists('test_result.json')
    with open('test_result.json', 'r') as f:
        results = json.load(f)

    # Check top-level keys (countries)
    assert set(results.keys()) == {'IN', 'US', 'ZA'}

    # Check structure for IN (e.g., postcode area 40)
    in_data = results['IN']
    assert '40' in in_data
    assert isinstance(in_data['40'], dict)
    assert "people" in in_data['40']
    assert "mean_amount" in in_data['40']

def test_calculation_accuracy(setup_files):
    """Tests if the calculated mean and count are correct based on sample data."""
    analyze_participants(input_csv='test_participants.csv', output_json='test_result.json')
    with open('test_result.json', 'r') as f:
        results = json.load(f)

    # Test Case 1: IN, Area 40 (IDs 1 & 2). Amounts: 212.00, 881.50. Count=2. Mean=(212+881.5)/2 = 546.75
    assert results['IN']['40']['people'] == 2
    assert results['IN']['40']['mean_amount'] == 546.75

    # Test Case 2: IN, Area 56 (ID 5). Amount: 858.25. Count=1. Mean=858.25
    assert results['IN']['56']['people'] == 1
    assert results['IN']['56']['mean_amount'] == 858.25

    # Test Case 3: US, Area 60 (ID 3). Amount: 253.50. Count=1. Mean=253.50
    assert results['US']['60']['people'] == 1
    assert results['US']['60']['mean_amount'] == 253.5

def test_file_not_found(tmp_path):
    """Tests behavior when the input CSV does not exist."""
    # We don't care about the output file in this specific test, just that it runs without crash
    with pytest.raises(SystemExit) as excinfo: # analyze_participants prints error but doesn't raise standard exception, testing print logic might be complex, but we check for expected behavior absence of crash/success path
        analyze_participants(input_csv='non_existent_file.csv', output_json='dummy.json')

def test_empty_input():
    """Tests handling of an empty CSV file."""
    csv_path = 'empty_participants.csv'
    with open(csv_path, 'w') as f:
        f.write("person_id,family_name,given_name,country_code,postcode,amount\n")

    analyze_participants(input_csv=csv_path, output_json='empty_result.json')

    assert os.path.exists('empty_result.json')
    with open('empty_result.json', 'r') as f:
        results = json.load(f)
    assert results == {}
