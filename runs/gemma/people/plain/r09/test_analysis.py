import pytest
import pandas as pd
import json
from unittest.mock import patch, mock_open
from analysis import analyze_visits # Assuming the file is named analysis.py

def create_dummy_csv(data):
    """Creates a dummy CSV file for testing."""
    df = pd.DataFrame(data)
    with open("test_visits.csv", "w") as f:
        f.write("family_name,given_name,country_code,postcode,amount\n")
        for index, row in df.iterrows():
            f.write(f"{row['family_name']},{row['given_name']},{row['country_code']},{row['postcode']},{row['amount']}\n")

def read_result_json(filename="test_result.json"):
    """Reads and returns the content of a JSON file."""
    with open(filename, 'r') as f:
        return json.load(f)

def test_analysis_success():
    """Tests if the analysis function correctly aggregates data for multiple unique persons."""
    test_data = [
        # Person 1: Lee in FR (2 rows, total 699.50)
        {"family_name": "Lee", "given_name": "Amara", "country_code": "FR", "postcode": "31000", "amount": 372.50},
        {"family_name": "Lee", "given_name": "Amara", "country_code": "FR", "postcode": "69001", "amount": 327.00},
        # Person 2: Weber in US (1 row, total 363.00)
        {"family_name": "Weber", "given_name": "Thabo", "country_code": "US", "postcode": "10001", "amount": 363.00},
        # Person 3: Dube in FR (1 row, total 71.50)
        {"family_name": "Dube", "given_name": "Thabo", "country_code": "FR", "postcode": "69001", "amount": 71.50},
        # Person 4: Kim in FR (1 row, total 327.00) - Note: Same country/given name as Lee but different family name
        {"family_name": "Kim", "given_name": "Amara", "country_code": "FR", "postcode": "69001", "amount": 327.00},
        # Person 5: Smith in KE (1 row, total 462.25)
        {"family_name": "Smith", "given_name": "Tendai", "country_code": "KE", "postcode": "80100", "amount": 462.25},
    ]

    input_file = "test_visits.csv"
    output_file = "test_result.json"
    create_dummy_csv(test_data)

    # Run the analysis function using the test file names
    analyze_visits(input_file=input_file, output_file=output_file)

    # Assert results
    results = read_result_json(output_file)

    assert len(results) == 5  # Check if all unique persons were found

    # Check aggregation for Lee (FR/Amara)
    lee = next((r for r in results if r['family_name'] == 'Lee' and r['given_name'] == 'Amara' and r['country_code'] == 'FR'), None)
    assert lee is not None
    assert lee['rows'] == 2
    assert abs(lee['total'] - 699.50) < 1e-6

    # Check aggregation for Weber (US/Thabo)
    weber = next((r for r in results if r['family_name'] == 'Weber' and r['given_name'] == 'Thabo' and r['country_code'] == 'US'), None)
    assert weber is not None
    assert weber['rows'] == 1
    assert abs(weber['total'] - 363.00) < 1e-6

    # Check Kim (FR/Amara) vs Lee (FR/Amara) uniqueness
    kim = next((r for r in results if r['family_name'] == 'Kim' and r['given_name'] == 'Amara' and r['country_code'] == 'FR'), None)
    assert kim is not None
    # Kim should have 1 row, total 327.00 (distinct from Lee's aggregate)
    assert kim['rows'] == 1
    assert abs(kim['total'] - 327.00) < 1e-6


def test_file_not_found():
    """Tests handling of missing input file."""
    # We patch print to prevent pollution during the test run, though we expect an error message
    with patch('builtins.print') as mock_print:
        analyze_visits(input_file="non_existent_file.csv", output_file="dummy.json")
        mock_print.assert_called_with("Error: Input file 'non_existent_file.csv' not found.")

def test_empty_csv():
    """Tests behavior when the CSV is empty (only headers)."""
    test_data = [] # Empty data rows
    input_file = "empty.csv"
    output_file = "empty_result.json"
    create_dummy_csv(test_data)

    analyze_visits(input_file=input_file, output_file=output_file)

    results = read_result_json(output_file)
    assert results == []

# To run tests: save the code above into test_analysis.py and use 'pytest' in terminal.
