import pytest
import pandas as pd
import json
from analysis import analyze_visits
import os

# Test data setup based on the problem description
SAMPLE_DATA = """family_name,given_name,country_code,postcode,amount
Lee,Amara,FR,31000,372.50
Weber,Thabo,US,10001,363.00
Dube,Thabo,FR,69001,71.50
Kim,Amara,FR,69001,327.00
Smith,Tendai,KE,80100,462.25"""

@pytest.fixture(scope="function")
def setup_files():
    """Fixture to create the input CSV and clean up afterwards."""
    input_csv = 'test_visits.csv'
    output_json = 'test_result.json'
    
    # Create the dummy input file
    with open(input_csv, 'w') as f:
        f.write(SAMPLE_DATA)

    yield input_csv, output_json

    # Cleanup after test execution
    if os.path.exists(input_csv):
        os.remove(input_csv)
    if os.path.exists(output_json):
        os.remove(output_json)


def test_analysis_accuracy(setup_files):
    """
    Tests that the aggregation logic correctly calculates rows and total amount 
    for each unique person based on the sample data.
    """
    input_csv, output_json = setup_files
    
    # Execute the function under test
    analyze_visits(input_csv, output_json)

    # Verify the output file exists
    assert os.path.exists(output_json)
    
    # Load the result
    with open(output_json, 'r') as f:
        result = json.load(f)

    # --- Expected Results Calculation ---
    # 1. Lee, Amara, FR: Rows=1, Total=372.50
    # 2. Weber, Thabo, US: Rows=1, Total=363.00
    # 3. Dube, Thabo, FR: Rows=1, Total=71.50
    # 4. Kim, Amara, FR: Rows=1, Total=327.00
    # 5. Smith, Tendai, KE: Rows=1, Total=462.25
    
    expected_data = [
        {"family_name": "Lee", "given_name": "Amara", "country_code": "FR", "rows": 1, "total": 372.50},
        {"family_name": "Weber", "given_name": "Thabo", "country_code": "US", "rows": 1, "total": 363.00},
        {"family_name": "Dube", "given_name": "Thabo", "country_code": "FR", "rows": 1, "total": 71.50},
        {"family_name": "Kim", "given_name": "Amara", "country_code": "FR", "rows": 1, "total": 327.00},
        {"family_name": "Smith", "given_name": "Tendai", "country_code": "KE", "rows": 1, "total": 462.25}
    ]

    # Since the order of output rows might not be guaranteed by pandas groupby 
    # unless explicitly sorted, we sort both lists for comparison.
    def sort_key(item):
        return (item['family_name'], item['given_name'], item['country_code'])

    sorted_result = sorted(result, key=sort_key)
    sorted_expected = sorted(expected_data, key=sort_key)

    # Assert that the structure and content match exactly
    assert len(sorted_result) == len(sorted_expected), "The number of records does not match."
    for i in range(len(sorted_expected)):
        # Use pytest.approx for floating point comparisons if necessary, 
        # but direct comparison should work given the input types.
        assert sorted_result[i] == sorted_expected[i], f"Mismatch at index {i}. Expected {sorted_expected[i]}, got {sorted_result[i]}"


def test_aggregation_multiple_visits():
    """Tests aggregation when a person appears multiple times."""
    input_csv = 'test_multi.csv'
    output_json = 'test_multi_result.json'

    # Lee, Amara, FR: 372.50 + 327.00 = 699.50 (Rows = 2)
    MULTI_DATA = """family_name,given_name,country_code,postcode,amount
Lee,Amara,FR,31000,372.50
Kim,Amara,FR,69001,327.00"""

    with open(input_csv, 'w') as f:
        f.write(MULTI_DATA)
    
    analyze_visits(input_csv, output_json)

    with open(output_json, 'r') as f:
        result = json.load(f)

    # Expected result for Lee, Amara, FR
    expected = [
        {"family_name": "Lee", "given_name": "Amara", "country_code": "FR", "rows": 2, "total": 699.50}
    ]
    
    # Check that the result contains exactly one entry matching the expectation
    assert len(result) == 1
    assert result[0]['family_name'] == expected[0]['family_name']
    assert result[0]['rows'] == expected[0]['rows']
    assert result[0]['total'] == pytest.approx(expected[0]['total'])

    # Cleanup
    os.remove(input_csv)
    os.remove(output_json)


def test_file_not_found():
    """Tests error handling when the input CSV does not exist."""
    import sys
    from unittest.mock import patch
    
    with patch('sys.stderr') as mock_stderr:
        analyze_visits("non_existent_file.csv", "output.json")
        # Check if an appropriate error message was printed to stderr
        args, _ = mock_stderr.call_args
        assert "Error: Input file not found" in args[0]

