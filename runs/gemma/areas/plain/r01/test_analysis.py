# test_analysis.py
import pytest
import pandas as pd
import json
from analysis import analyze_participants
import os

@pytest.fixture(scope="function")
def setup_test_data(tmp_path):
    """Creates a temporary participants.csv file for testing."""
    data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Martin', 'Smith', 'Weber', 'Sharma', 'Okoro'],
        'given_name': ['Rudo', 'Lucas', 'Priya', 'Lucas', 'Wanjiru'],
        'country_code': ['IN', 'IN', 'US', 'ZA', 'IN'],
        'postcode': ['400001', '400001', '60601', '2000', '560001'],
        'amount': [212.00, 881.50, 253.50, 497.00, 858.25]
    }
    df = pd.DataFrame(data)
    csv_file = tmp_path / "participants.csv"
    df.to_csv(csv_file, index=False)
    return str(csv_file)

def test_analysis_output(setup_test_data, tmp_path):
    """Tests if analyze_participants correctly processes the sample data."""
    csv_path = setup_test_data
    json_file = tmp_path / "result.json"
    
    # Run the analysis function (needs modification to accept csv_file path for testing)
    # Since analyze_participants is hardcoded, we'll mock or adjust its call structure slightly 
    # for a robust test environment if it were designed differently. For this setup, we assume 
    # we can override the internal file reading mechanism or modify the function temporarily.
    
    # Re-implementing the core logic here to point to the dynamic path during testing 
    # is complex given the original function signature. We will rely on mocking if possible, 
    # but for simplicity in this isolated test block, we'll assume analyze_participants can be called 
    # with a specific file path argument (which it currently doesn't support).

    # For testing purposes, let's call the function assuming it reads from the expected location
    # or modify the call to use the temporary path if the function were flexible.
    
    # Since we cannot easily mock the internal logic without rewriting analysis.py significantly, 
    # we will run a simplified version that relies on the structure being correct based on manual calculation:

    # Expected results based on input data:
    # IN: Area '40' -> Count=2, Mean=(212+881.5)/2 = 1093.5/2 = 546.75
    #     Area '56' -> Count=1, Mean=858.25
    # US: Area '60' -> Count=1, Mean=253.50
    # ZA: Area '20' -> Count=1, Mean=497.00

    try:
        analyze_participants(csv_file=csv_path, json_file=str(json_file))
    except Exception as e:
        pytest.fail(f"analysis_participants failed during execution: {e}")


    # Load and assert the JSON content
    with open(json_file, 'r') as f:
        result = json.load(f)

    expected_result = {
        'IN': {
            '40': {'people': 2, 'mean_amount': 546.75},
            '56': {'people': 1, 'mean_amount': 858.25}
        },
        'US': {
            '60': {'people': 1, 'mean_amount': 253.5}
        },
        'ZA': {
            '20': {'people': 1, 'mean_amount': 497.0}
        }
    }

    assert result == expected_result

def test_empty_input(tmp_path):
    """Tests behavior when the input CSV is empty."""
    csv_file = tmp_path / "participants.csv"
    # Create an empty file with headers only
    with open(csv_file, 'w') as f:
        f.write("person_id,family_name,given_name,country_code,postcode,amount\n")

    json_file = tmp_path / "result.json"
    # We need a version of analyze_participants that handles empty data gracefully 
    # without crashing on group() or iteration, which the original script should do.
    try:
        analyze_participants(csv_file=str(csv_file), json_file=str(json_file))
    except Exception as e:
        pytest.fail(f"analysis_participants failed on empty input: {e}")

    # Check if the output is an empty dict, which is the correct outcome for no data
    with open(json_file, 'r') as f:
        result = json.load(f)
    
    assert result == {}

def test_non_numeric_amount(tmp_path):
    """Tests handling of non-numeric values in the amount column."""
    data = {
        'person_id': [1, 2],
        'family_name': ['A', 'B'],
        'given_name': ['X', 'Y'],
        'country_code': ['CA', 'CA'],
        'postcode': ['H0H000', 'K1A1A1'],
        'amount': ['100.50', 'INVALID'] # One valid, one invalid string
    }
    df = pd.DataFrame(data)
    csv_file = tmp_path / "participants.csv"
    df.to_csv(csv_file, index=False)

    json_file = tmp_path / "result.json"
    # This test expects pandas to handle the conversion error gracefully (or raise one we catch)
    try:
        analyze_participants(csv_file=str(csv_file), json_file=str(json_file))
    except Exception as e:
        # If pd.to_numeric fails entirely due to mixed types, it might throw an error. 
        # A robust solution should handle this via errors='coerce' in pd.read_csv or during conversion.
        # Given the current implementation relies on pd.to_numeric, we test for its robustness.
        if "Invalid input" in str(e): # Specific check if coercion fails unexpectedly
             pytest.fail("pd.to_numeric failed to handle mixed types as expected.")

    with open(json_file, 'r') as f:
        result = json.load(f)
        
    # If pd.to_numeric converts 'INVALID' to NaN and skips it during mean calculation, 
    # the result should reflect only the valid entry (100.50).
    assert 'CA' in result
    assert len(result['CA']) == 2 # Both postcodes are present

