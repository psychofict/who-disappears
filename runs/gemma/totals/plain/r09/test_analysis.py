import pytest
import pandas as pd
from analysis import analyze_customers
import json
import os

# Fixtures for setup/teardown
@pytest.fixture(scope="function")
def setup_files():
    """Creates a temporary customers.csv file before each test."""
    data = {
        'person_id': [1, 2, 3, 4, 5, 6],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo', 'Weber'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire', 'Jane'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE', 'ZA'],
        'postcode': [6001, 2000, 8001, '13001', 40100, 9000],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00, 100.00]
    }
    df = pd.DataFrame(data)
    input_csv = 'test_customers.csv'
    output_json = 'test_result.json'

    df.to_csv(input_csv, index=False)
    yield input_csv, output_json # Yield resources to the test function
    
    # Teardown: Clean up generated files
    if os.path.exists(input_csv):
        os.remove(input_csv)
    if os.path.exists(output_json):
        os.remove(output_json)

def test_successful_analysis(setup_files):
    """Tests if the analysis function produces the correct structure and values."""
    input_csv, output_json = setup_files

    # Run the analysis
    analyze_customers(input_csv, output_json)

    # Assert file creation
    assert os.path.exists(output_json)

    # Load and validate the JSON result
    with open(output_json, 'r') as f:
        result = json.load(f)

    # Expected results based on test_customers.csv data:
    # ZA: 4 people (1,2,3,6), Total: 59.25+507.25+271.00+100.00 = 937.50, Families: Weber, Ncube, Lee -> 3
    # FR: 1 person (4), Total: 206.50, Families: Müller -> 1
    # KE: 1 person (5), Total: 442.00, Families: Moyo -> 1
    expected = {
        "ZA": {"people": 4, "total": 937.50, "family_names": 3},
        "FR": {"people": 1, "total": 206.50, "family_names": 1},
        "KE": {"people": 1, "total": 442.00, "family_names": 1}
    }

    # Check structure and values (using pytest's approximate comparison for floats)
    assert result == expected, f"Expected {expected}, but got {result}"


def test_file_not_found():
    """Tests error handling when the input CSV does not exist."""
    with pytest.raises(FileNotFoundError):
        analyze_customers('non_existent_file.csv', 'output.json')

def test_missing_columns():
    """Tests error handling when required columns are missing from the CSV."""
    input_csv = 'bad_schema.csv'
    with open(input_csv, 'w') as f:
        f.write("id,name,country\n1,A,ZA") # Missing amount and family_name
    output_json = 'test_result.json'

    with pytest.raises(ValueError) as excinfo:
        analyze_customers(input_csv, output_json)
    assert "must contain 'country_code', 'amount', and 'family_name'" in str(excinfo.value)
    os.remove(input_csv)

def test_empty_file():
    """Tests behavior when the CSV file is empty."""
    input_csv = 'empty.csv'
    output_json = 'empty_result.json'
    # Create an empty but correctly structured CSV (only header)
    with open(input_csv, 'w') as f:
        f.write("person_id,family_name,given_name,country_code,postcode,amount\n")

    analyze_customers(input_csv, output_json)

    assert os.path.exists(output_json)
    with open(output_json, 'r') as f:
        result = json.load(f)
    # Should result in an empty dictionary if no data rows are processed
    assert result == {}
