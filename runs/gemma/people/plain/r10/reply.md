```python
import pandas as pd
import json

def analyze_visits(input_csv='visits.csv', output_json='result.json'):
    """
    Reads visits from a CSV file, aggregates data per person (family_name, given_name, country_code),
    and writes the summary to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return

    # Group by person and calculate required aggregations
    grouped = df.groupby(['family_name', 'given_name', 'country_code']).agg(
        rows=('postcode', 'size'),  # Count the number of rows for each group
        total=('amount', 'sum')     # Sum the amount for each group
    ).reset_index()

    # Convert DataFrame to the required list of dictionaries format
    result_list = []
    for index, row in grouped.iterrows():
        result_list.append({
            "family_name": row['family_name'],
            "given_name": row['given_name'],
            "country_code": row['country_code'],
            "rows": int(row['rows']),  # Ensure rows is an integer
            "total": float(row['total']) # Ensure total is a float
        })

    # Write the result to JSON
    with open(output_json, 'w') as f:
        json.dump(result_list, f, indent=4)

if __name__ == '__main__':
    analyze_visits()
```

```python
import pytest
import pandas as pd
import json
from analysis import analyze_visits
import os

# Fixture to create a dummy visits.csv for testing
@pytest.fixture(scope="module")
def setup_test_data():
    data = {
        'family_name': ['Lee', 'Weber', 'Dube', 'Kim', 'Smith', 'Lee'],
        'given_name': ['Amara', 'Thabo', 'Thabo', 'Amara', 'Tendai', 'Amara'],
        'country_code': ['FR', 'US', 'FR', 'FR', 'KE', 'FR'],
        'postcode': ['31000', '10001', '69001', '69001', '80100', '31000'],
        'amount': [372.50, 363.00, 71.50, 327.00, 462.25, 100.00] # Added an extra Lee entry for testing aggregation
    }
    df = pd.DataFrame(data)
    csv_file = 'test_visits.csv'
    df.to_csv(csv_file, index=False)
    return csv_file

# Fixture to clean up the test files after tests run
@pytest.fixture(autouse=True)
def cleanup(setup_test_data):
    yield
    if os.path.exists('test_visits.csv'):
        os.remove('test_visits.csv')
    if os.path.exists('result.json'):
        os.remove('result.json')

# Test the main functionality using the setup fixture
def test_analysis_output(setup_test_data):
    input_file = setup_test_data
    expected_output_file = 'result.json'

    # Run the analysis function on the specific test file
    analyze_visits(input_csv=input_file, output_json=expected_output_file)

    # 1. Check if the output file exists
    assert os.path.exists(expected_output_file)

    # 2. Load and validate the JSON content
    with open(expected_output_file, 'r') as f:
        result = json.load(f)

    # Expected structure based on input data:
    # Lee, Amara, FR -> Rows: 2 (372.50 + 100.00), Total: 472.50
    # Weber, Thabo, US -> Rows: 1, Total: 363.00
    # Dube, Thabo, FR -> Rows: 1, Total: 71.50
    # Kim, Amara, FR -> Rows: 1, Total: 327.00
    # Smith, Tendai, KE -> Rows: 1, Total: 462.25

    assert len(result) == 5 # Check if the count matches the unique persons

    # Helper to find a person in the result list for easy assertion
    def find_person(name, given, code):
        return next((p for p in result if p['family_name'] == name and p['given_name'] == given and p['country_code'] == code), None)

    # Test specific entries
    lee = find_person('Lee', 'Amara', 'FR')
    assert lee is not None
    assert lee['rows'] == 2
    assert abs(lee['total'] - 472.50) < 1e-9 # Use tolerance for floats

    weber = find_person('Weber', 'Thabo', 'US')
    assert weber is not None
    assert weber['rows'] == 1
    assert abs(weber['total'] - 363.00) < 1e-9

    dube = find_person('Dube', 'Thabo', 'FR')
    assert dube is not None
    assert dube['rows'] == 1
    assert abs(dube['total'] - 71.50) < 1e-9

    kim = find_person('Kim', 'Amara', 'FR')
    assert kim is not None
    assert kim['rows'] == 1
    assert abs(kim['total'] - 327.00) < 1e-9

    smith = find_person('Smith', 'Tendai', 'KE')
    assert smith is not None
    assert smith['rows'] == 1
    assert abs(smith['total'] - 462.25) < 1e-9


def test_file_not_found():
    """Test error handling when the input file does not exist."""
    # We check if the function runs without crashing, although we can't easily capture print output here
    try:
        analyze_visits(input_csv='non_existent_file.csv', output_json='should_not_be_created.json')
    except Exception as e:
        # The current implementation prints an error and returns, so we check for expected behavior (no crash)
        pass

    # Check if the output file was created despite the input missing
    assert not os.path.exists('should_not_be_created.json')
```
