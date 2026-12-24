import pytest
import pandas as pd
import json
import os
from analysis import analyze_customers

@pytest.fixture(scope="module")
def setup_files():
    """Fixture to create a dummy customers.csv for testing."""
    data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE'],
        'postcode': ['6001', '2000', '8001', '13001', '40100'],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00]
    }
    df = pd.DataFrame(data)
    input_path = 'test_customers.csv'
    output_path = 'test_result.json'

    # Create the input file
    df.to_csv(input_path, index=False)
    yield input_path, output_path

    # Cleanup: Remove created files after tests run
    if os.path.exists(input_path):
        os.remove(input_path)
    if os.path.exists(output_path):
        os.remove(output_path)

def test_analysis_logic(setup_files):
    """Tests the core functionality of analyze_customers using a controlled input."""
    input_path, output_path = setup_files
    
    # Run the analysis function
    analyze_customers(input_filepath=input_path, output_filepath=output_path)

    # Check if the output file exists
    assert os.path.exists(output_path)

    # Load and validate the JSON result
    with open(output_path, 'r') as f:
        result = json.load(f)

    # --- Expected Output Calculation based on setup data ---
    # ZA: 3 people (Weber, Ncube, Lee). Total amount: 59.25 + 507.25 + 271.00 = 837.50. Unique names: 3
    # FR: 1 person (Müller). Total amount: 206.50. Unique names: 1
    # KE: 1 person (Moyo). Total amount: 442.00. Unique names: 1

    expected_result = {
        "ZA": {"people": 3, "total": 837.50, "family_names": 3},
        "FR": {"people": 1, "total": 206.50, "family_names": 1},
        "KE": {"people": 1, "total": 442.00, "family_names": 1}
    }

    # Assert that the generated result matches the expected result exactly
    assert result == expected_result

def test_empty_input():
    """Tests behavior when customers.csv is empty."""
    input_path = 'empty_customers.csv'
    output_path = 'empty_result.json'
    
    # Create an empty CSV with headers
    pd.DataFrame(columns=['person_id', 'family_name', 'given_name', 'country_code', 'postcode', 'amount']).to_csv(input_path, index=False)

    analyze_customers(input_filepath=input_path, output_filepath=output_path)
    
    assert os.path.exists(output_path)
    with open(output_path, 'r') as f:
        result = json.load(f)
    
    # An empty input should result in an empty dictionary
    assert result == {}

def test_file_not_found():
    """Tests error handling when the input file does not exist."""
    import builtins
    # Capture stdout to check if the error message is printed
    with builtins.patch('sys.stdout', new=builtins.StringIO()) as fake_out:
        analyze_customers(input_filepath="non_existent_file.csv", output_filepath="should_not_be_written.json")
        output = fake_out.getvalue()
    
    assert "Error: Input file not found" in output

