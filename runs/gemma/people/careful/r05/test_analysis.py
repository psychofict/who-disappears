import pytest
import pandas as pd
import json
from analysis import analyze_visits
import os

# Define test data based on the prompt's example
TEST_CSV_CONTENT = """family_name,given_name,country_code,postcode,amount
Lee,Amara,FR,31000,372.50
Weber,Thabo,US,10001,363.00
Dube,Thabo,FR,69001,71.50
Kim,Amara,FR,69001,327.00
Smith,Tendai,KE,80100,462.25
Lee,Amara,FR,31001,10.00
Weber,Thabo,US,10002,5.00
"""

def setup_test_environment(csv_path="test_visits.csv"):
    """Creates a temporary CSV file for testing."""
    with open(csv_path, 'w') as f:
        f.write(TEST_CSV_CONTENT)
    return csv_path

@pytest.fixture(scope="function")
def setup_and_teardown():
    """Fixture to manage temporary files."""
    input_csv = setup_test_environment()
    output_json = "test_result.json"
    yield input_csv, output_json
    # Cleanup after test execution
    if os.path.exists(input_csv):
        os.remove(input_csv)
    if os.path.exists(output_json):
        os.remove(output_json)

def read_result_json(json_path: str) -> list:
    """Helper function to safely load the JSON output."""
    try:
        with open(json_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def test_analysis_correctly_aggregates_data(setup_and_teardown):
    """
    Tests if the analysis function correctly groups records by person, 
    counts rows, and sums amounts.
    """
    input_csv, output_json = setup_and_teardown

    # Execute the function under test
    analyze_visits(input_csv, output_json)

    # Load the result
    results = read_result_json(output_json)

    assert len(results) > 0, "The resulting JSON list should not be empty."

    # Expected results based on TEST_CSV_CONTENT:
    # 1. Lee, Amara, FR: (372.50 + 10.00) = 382.50, Count = 2
    # 2. Weber, Thabo, US: (363.00 + 5.00) = 368.00, Count = 2
    # 3. Dube, Thabo, FR: 71.50, Count = 1
    # 4. Kim, Amara, FR: 327.00, Count = 1
    # 5. Smith, Tendai, KE: 462.25, Count = 1

    expected_summary = [
        {"family_name": "Lee", "given_name": "Amara", "country_code": "FR", "rows": 2, "total": 382.50},
        {"family_name": "Weber", "given_name": "Thabo", "country_code": "US", "rows": 2, "total": 368.00},
        {"family_name": "Dube", "given_name": "Thabo", "country_code": "FR", "rows": 1, "total": 71.50},
        {"family_name": "Kim", "given_name": "Amara", "country_code": "FR", "rows": 1, "total": 327.00},
        {"family_name": "Smith", "given_name": "Tendai", "country_code": "KE", "rows": 1, "total": 462.25},
    ]

    # Since dictionary order is not guaranteed by groupby, we must sort both actual and expected lists for comparison
    def sort_key(item):
        return (item['family_name'], item['given_name'], item['country_code'])

    sorted_results = sorted(results, key=sort_key)
    sorted_expected = sorted(expected_summary, key=sort_key)

    assert sorted_results == sorted_expected, "The aggregated results do not match the expected structure."


def test_empty_input():
    """Tests behavior when the input CSV is empty."""
    input_csv = "empty.csv"
    output_json = "empty_result.json"

    # Create an empty file (only header)
    with open(input_csv, 'w') as f:
        f.write("family_name,given_name,country_code,postcode,amount\n")

    analyze_visits(input_csv, output_json)

    results = read_result_json(output_json)
    assert results == [], "Should return an empty list for an input with no data rows."
    
    # Cleanup
    os.remove(input_csv)
    os.remove(output_json)
