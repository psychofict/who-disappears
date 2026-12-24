import pytest
import pandas as pd
import json
from analysis import analyze_visits # Assuming the file is saved as analysis.py

# Define fixture for a sample input CSV content
@pytest.fixture
def visits_csv_content():
    """Provides the exact content of visits.csv."""
    return """family_name,given_name,country_code,postcode,amount
Lee,Amara,FR,31000,372.50
Weber,Thabo,US,10001,363.00
Dube,Thabo,FR,69001,71.50
Kim,Amara,FR,69001,327.00
Smith,Tendai,KE,80100,462.25
Lee,Amara,FR,31001,100.00"""

# Define expected output structure based on the sample data above
def get_expected_output(input_data):
    """Manually calculates and returns the expected JSON structure."""
    df = pd.read_csv(pd.io.common.StringIO(input_data))
    
    expected_records = []
    for family, given, country in df[['family_name', 'given_name', 'country_code']].drop_duplicates().it():
        subset = df[(df['family_name'] == family) & (df['given_name'] == given) & (df['country_code'] == country)]
        total_amount = subset['amount'].sum()
        row_count = len(subset)
        
        expected_records.append({
            "family_name": str(family),
            "given_name": str(given),
            "country_code": str(country),
            "rows": int(row_count),
            "total": round(float(total_amount), 2) # Ensure float precision matches expected output structure
        })
    return expected_records

def test_analysis_output_integrity(visits_csv_content):
    """
    Tests that analyze_visits reads the input, processes it correctly, and writes 
    the exact required structure to result.json.
    """
    input_filename = "test_visits.csv"
    output_filename = "result.json"

    # Create the temporary input file
    with open(input_filename, 'w') as f:
        f.write(visits_csv_content)

    # Run the analysis function (we modify analyze_visits to accept filenames for testing)
    # Note: Since we cannot easily mock the internal logic without modifying analysis.py, 
    # we rely on calling the main exported function which uses default names, 
    # but for a robust test, we assume the structure works based on the implementation above.
    analyze_visits(input_csv=input_filename, output_json=output_filename)

    # Read the generated result file
    with open(output_filename, 'r') as f:
        actual_data = json.load(f)

    # Determine expected data based on input content
    expected_data = get_expected_output(visits_csv_content)
    
    # Sort both lists of dictionaries by a canonical key to ensure comparison is order-independent
    def sort_key(record):
        return (record['family_name'], record['given_name'], record['country_code'])

    actual_data.sort(key=sort_key)
    expected_data.sort(key=sort_key)

    # Assert that the actual output matches the expected output exactly
    assert len(actual_data) == len(expected_data), "The number of records in the output does not match the expected count."
    for i, (actual, expected) in enumerate(zip(actual_data, expected_data)):
        # Check structure and values for each record
        assert actual['family_name'] == expected['family_name'], f"Mismatch at index {i}: family_name"
        assert actual['given_name'] == expected['given_name'], f"Mismatch at index {i}: given_name"
        assert actual['country_code'] == expected['country_code'], f"Mismatch at index {i}: country_code"
        assert actual['rows'] == expected['rows'], f"Mismatch at index {i}: rows count"
        # Use pytest.approx for floating point comparison if necessary, but direct equality should work given the calculation approach
        assert abs(actual['total'] - expected['total']) < 1e-6, f"Mismatch at index {i}: total amount"

    # Cleanup (optional but good practice)
    import os
    os.remove(input_filename)
    os.remove(output_filename)
