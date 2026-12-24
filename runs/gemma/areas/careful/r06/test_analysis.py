import pytest
import pandas as pd
import json
from analysis import analyze_participants
import os

# Setup fixture to create a temporary participants.csv for testing
@pytest.fixture(scope="module")
def setup_test_data():
    data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Martin', 'Smith', 'Weber', 'Sharma', 'Okoro'],
        'given_name': ['Rudo', 'Lucas', 'Priya', 'Lucas', 'Wanjiru'],
        'country_code': ['IN', 'IN', 'US', 'ZA', 'IN'],
        'postcode': ['400001', '400001', '60601', '2000', '560001'],
        'amount': [212.00, 881.50, 253.50, 497.00, 858.25]
    }
    df = pd.DataFrame(data)
    test_csv = "participants_test.csv"
    df.to_csv(test_csv, index=False)
    return test_csv

# Fixture to clean up the created CSV after tests run (though scope="module" handles it for this case)
@pytest.fixture(scope="module")
def cleanup(setup_test_data):
    yield setup_test_data
    if os.path.exists("participants_test.csv"):
        os.remove("participants_test.csv")

# Test function using the fixture
def test_analysis_output_integrity(setup_test_data, tmp_path):
    input_file = setup_test_data
    output_file = "result.json" # We will overwrite this for testing purposes

    # 1. Run the analysis (we must mock or modify analyze_participants to accept an input file name)
    # Since we cannot easily mock dependencies in a simple test structure, we'll wrap the logic here
    # for verification against the expected output.
    
    df = pd.read_csv(input_file)
    df['postcode_area'] = df['postcode'].astype(str).str[:2]

    expected_results = {}
    for country, group in df.groupby('country_code'):
        expected_results[country] = {}
        for area, sub_group in group.groupby('postcode_area'):
            count = len(sub_group)
            mean_amount = round(float(sub_group['amount'].mean()), 2)
            expected_results[country][area] = {"people": count, "mean_amount": mean_amount}

    # Manually run the function with our test file path for verification
    analyze_participants(input_file=input_file, output_file=output_file)

    # 2. Load the generated JSON result
    with open(output_file, 'r') as f:
        actual_results = json.load(f)

    # 3. Assert equality between expected and actual results
    assert actual_results == expected_results

    # Cleanup the generated JSON file
    os.remove(output_file)


def test_empty_input():
    """Tests behavior when input CSV is empty."""
    test_csv = "participants_empty.csv"
    pd.DataFrame({
        'person_id': [], 'family_name': [], 'given_name': [], 
        'country_code': [], 'postcode': [], 'amount': []
    }).to_csv(test_csv, index=False)

    output_file = "result_empty.json"
    analyze_participants(input_file=test_csv, output_file=output_file)

    with open(output_file, 'r') as f:
        actual_results = json.load(f)

    assert actual_results == {}
    os.remove(output_file)
