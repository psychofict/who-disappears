# test_analysis.py
import pytest
import pandas as pd
import json
from analysis import analyze_customers
import os

@pytest.fixture
def sample_data():
    """Provides sample data for testing."""
    data = {
        'person_id': [1, 2, 3, 4, 5, 6],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo', 'Weber'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire', 'Jane'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE', 'ZA'],
        'postcode': [6001, 2000, 8001, 13001, 40100, 5000],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00, 10.00]
    }
    df = pd.DataFrame(data)
    return df

def create_mock_csv(tmp_path, df):
    """Creates a temporary customers.csv file for testing."""
    csv_file = tmp_path / "customers.csv"
    df.to_csv(csv_file, index=False)
    return str(csv_file)

def test_analysis_success(tmp_path):
    """Tests the main functionality with a standard dataset."""
    sample_data_df = sample_data()
    input_csv_path = create_mock_csv(tmp_path, sample_data_df)
    output_json_path = tmp_path / "result.json"

    # Run the analysis function using the temporary file path
    analyze_customers(input_csv=input_csv_path, output_json=str(output_json_path))

    assert os.path.exists(output_json_path)

    # Load and verify the JSON content
    with open(output_json_path, 'r') as f:
        result = json.load(f)

    # Expected results calculation based on sample data:
    # ZA: 4 people (1,2,3,6), Total: 59.25+507.25+271.00+10.00 = 847.50, Families: {Weber, Ncube, Lee} -> 3
    # FR: 1 person (4), Total: 206.50, Families: {Müller} -> 1
    # KE: 1 person (5), Total: 442.00, Families: {Moyo} -> 1

    assert 'ZA' in result
    assert result['ZA']['people'] == 4
    assert result['ZA']['total'] == 847.50
    assert result['ZA']['family_names'] == 3

    assert 'FR' in result
    assert result['FR']['people'] == 1
    assert result['FR']['total'] == 206.50
    assert result['FR']['family_names'] == 1

    assert 'KE' in result
    assert result['KE']['people'] == 1
    assert result['KE']['total'] == 442.00
    assert result['KE']['family_names'] == 1


def test_empty_csv(tmp_path):
    """Tests the behavior when the input CSV is empty."""
    empty_df = pd.DataFrame({
        'person_id': [], 'family_name': [], 'given_name': [], 'country_code': [], 'postcode': [], 'amount': []
    })
    input_csv_path = create_mock_csv(tmp_path, empty_df)
    output_json_path = tmp_path / "result.json"

    analyze_customers(input_csv=input_csv_path, output_json=str(output_json_path))

    assert os.path.exists(output_json_path)
    with open(output_json_path, 'r') as f:
        result = json.load(f)
    assert result == {}


def test_file_not_found(tmp_path):
    """Tests handling of a non-existent input file."""
    # We expect this to print an error message but not crash the test suite
    import builtins
    original_print = builtins.print
    try:
        builtins.print = lambda *args, **kwargs: None # Mock print to suppress output during test
        analyze_customers(input_csv="non_existent_file.csv", output_json=tmp_path / "result.json")
    finally:
        builtins.print = original_print

    # We verify that the expected failure mode (no file created) is handled gracefully
    assert not os.path.exists(tmp_path / "result.json")
