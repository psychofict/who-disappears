# test_analysis.py
import pytest
import pandas as pd
import json
from analysis import analyze_visits
from io import StringIO
import os

def create_dummy_csv(filename, csv_data):
    """Helper function to create a temporary CSV file."""
    with open(filename, 'w') as f:
        f.write(csv_data)

def read_result_json(filename):
    """Helper function to read and return the content of the result JSON."""
    if not os.path.exists(filename):
        return None
    with open(filename, 'r') as f:
        return json.load(f)

def test_analysis_basic_case():
    """Tests aggregation logic with a small, controlled dataset."""
    input_file = "test_visits.csv"
    output_file = "test_result.json"

    # Data setup:
    # Lee/Amara/FR appears twice (372.50 + 327.00) -> Total 709.50, Rows 2
    # Weber/Thabo/US appears once -> Total 363.00, Rows 1
    # Dube/Thabo/FR appears once -> Total 71.50, Rows 1
    csv_data = """family_name,given_name,country_code,postcode,amount
Lee,Amara,FR,31000,372.50
Weber,Thabo,US,10001,363.00
Dube,Thabo,FR,69001,71.50
Lee,Amara,FR,69001,327.00
Kim,Amara,FR,69001,100.00""" # Adding Kim to check distinct grouping

    create_dummy_csv(input_file, csv_data)

    # Run the analysis function
    analyze_visits(input_file, output_file)

    # Read the result
    result = read_result_json(output_file)

    assert result is not None
    
    # Check counts and totals for specific entries (order might vary based on pandas implementation, so we check existence)
    expected_people = {
        ("Lee", "Amara", "FR"): {"rows": 2, "total": 709.50},
        ("Weber", "Thabo", "US"): {"rows": 1, "total": 363.00},
        ("Dube", "Thabo", "FR"): {"rows": 1, "total": 71.50},
        ("Kim", "Amara", "FR"): {"rows": 1, "total": 100.00}
    }

    # Convert results list to a dictionary keyed by (name, given_name, country) for easy lookup
    result_map = {
        (r['family_name'], r['given_name'], r['country_code']): r 
        for r in result
    }

    assert len(result_map) == 4 # Ensure all unique people were captured
    
    # Validate data integrity for each expected entry
    for (fn, gn, cc), expected in expected_people.items():
        assert fn in result_map
        actual = result_map[(fn, gn, cc)]
        assert actual['rows'] == expected['rows']
        # Use pytest.approx for floating point comparisons
        assert actual['total'] == pytest.approx(expected['total'])

    # Cleanup
    os.remove(input_file)
    os.remove(output_file)


def test_analysis_empty_csv():
    """Tests behavior when the input CSV is empty (only headers)."""
    input_file = "empty_test.csv"
    output_file = "empty_result.json"

    # Create a file with only headers
    create_dummy_csv(input_file, "family_name,given_name,country_code,postcode,amount\n")

    analyze_visits(input_file, output_file)

    result = read_result_json(output_file)
    assert result == []

    # Cleanup
    os.remove(input_file)
    os.remove(output_file)


def test_analysis_file_not_found():
    """Tests error handling when the input CSV does not exist."""
    non_existent_file = "i_do_not_exist.csv"
    output_file = "error_result.json"
    
    # We primarily check that the function runs without crashing, as printing errors is side-effect driven
    try:
        analyze_visits(non_existent_file, output_file)
    except Exception as e:
        pytest.fail(f"analysis_visits raised an unexpected exception for missing file: {e}")

    # Ensure the output file was not created (or is empty/irrelevant if error handling prints to stdout)
    if os.path.exists(output_file):
        os.remove(output_file)
