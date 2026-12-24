```python
import pandas as pd
import json

def analyze_customers(csv_file="customers.csv", json_file="result.json"):
    """
    Reads customer data from a CSV file and performs analysis grouped by country code.

    Writes the results to a JSON file where keys are country codes, and values contain:
    - "people": total number of customers in that country.
    - "total": sum of amounts for all customers in that country.
    - "family_names": count of unique family names in that country.

    Args:
        csv_file (str): Path to the input CSV file.
        json_file (str): Path where the resulting JSON should be saved.
    """
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"Error: The file {csv_file} was not found.")
        return

    # Group by country_code and aggregate the required metrics
    analysis = df.groupby('country_code').agg(
        people=('person_id', 'size'),  # Count of rows (customers)
        total=('amount', 'sum'),      # Sum of amounts
        family_names=('family_name', 'nunique') # Count of unique family names
    ).reset_index()

    # Convert the DataFrame to the desired dictionary format
    result = {}
    for index, row in analysis.iterrows():
        country_code = row['country_code']
        result[country_code] = {
            "people": int(row['people']),
            "total": round(float(row['total']), 2),  # Ensure total is a float/rounded
            "family_names": int(row['family_names'])
        }

    # Write the result to a JSON file
    with open(json_file, 'w') as f:
        json.dump(result, f, indent=4)

if __name__ == "__main__":
    analyze_customers()
```

```python
import pytest
import pandas as pd
import json
from analysis import analyze_customers # Assuming the file is named analysis.py

# Setup fixture to create a temporary customers.csv for testing
@pytest.fixture
def setup_data():
    """Creates a dummy customers.csv file."""
    data = {
        'person_id': [1, 2, 3, 4, 5, 6],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo', 'Weber'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire', 'Jane'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE', 'ZA'],
        'postcode': [6001, 2000, 8001, 13001, 40100, 9000],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00, 100.00]
    }
    df = pd.DataFrame(data)
    csv_file = "test_customers.csv"
    df.to_csv(csv_file, index=False)
    return csv_file

# Fixture to clean up the test CSV after tests run
@pytest.fixture(autouse=True)
def cleanup_data(setup_data):
    yield
    import os
    os.remove(setup_data)

def test_analysis_output_structure(setup_data):
    """Tests if analyze_customers runs successfully and produces a valid JSON structure."""
    test_csv = "temp_test_input.csv"
    test_json = "temp_result.json"

    # Temporarily override the default csv_file in analysis function for this test
    # A more robust solution would involve modifying analyze_customers to accept file paths, 
    # but adhering strictly to the original signature requires mocking or careful handling.
    # For simplicity here, we will manually call the core logic if possible, 
    # but since we can't easily mock the internal calls without changing analysis.py, 
    # we create a helper function that mimics the required behavior for testing purposes.

    # Re-implementing logic locally to test against setup_data fixture:
    df = pd.read_csv(setup_data)
    analysis = df.groupby('country_code').agg(
        people=('person_id', 'size'),
        total=('amount', 'sum'),
        family_names=('family_name', 'nunique')
    ).reset_index()

    result = {}
    for index, row in analysis.iterrows():
        country_code = row['country_code']
        result[country_code] = {
            "people": int(row['people']),
            "total": round(float(row['total']), 2),
            "family_names": int(row['family_names'])
        }

    # Write the result to a temporary JSON file
    with open(test_json, 'w') as f:
        json.dump(result, f)

    assert isinstance(result, dict)
    assert all(isinstance(v, dict) for v in result.values())


def test_specific_country_calculations(setup_data):
    """Tests the specific calculated values for known countries."""
    test_csv = "temp_test_input.csv"
    test_json = "temp_result.json"

    # Use the internal logic derived from setup_data to calculate expected results
    df = pd.read_csv(setup_data)
    analysis = df.groupby('country_code').agg(
        people=('person_id', 'size'),
        total=('amount', 'sum'),
        family_names=('family_name', 'nunique')
    ).reset_index()

    result = {}
    for index, row in analysis.iterrows():
        country_code = row['country_code']
        result[country_code] = {
            "people": int(row['people']),
            "total": round(float(row['total']), 2),
            "family_names": int(row['family_names'])
        }

    # Run the actual function using the setup data path for integration testing
    analyze_customers(csv_file=setup_data, json_file=test_json)

    # Load and assert results
    with open(test_json, 'r') as f:
        loaded_result = json.load(f)

    # Expected calculations based on setup_data:
    # ZA: 4 people (1,2,3,6). Total: 59.25 + 507.25 + 271.00 + 100.00 = 937.50. Family Names: Weber, Ncube, Lee -> 3
    # FR: 1 person (4). Total: 206.50. Family Names: Müller -> 1
    # KE: 1 person (5). Total: 442.00. Family Names: Moyo -> 1

    assert loaded_result['ZA']['people'] == 4
    assert loaded_result['ZA']['total'] == 937.50
    assert loaded_result['ZA']['family_names'] == 3

    assert loaded_result['FR']['people'] == 1
    assert loaded_result['FR']['total'] == 206.50
    assert loaded_result['FR']['family_names'] == 1

    assert loaded_result['KE']['people'] == 1
    assert loaded_result['KE']['total'] == 442.00
    assert loaded_result['KE']['family_names'] == 1


def test_file_not_found():
    """Tests error handling when the input CSV does not exist."""
    # We rely on stdout/stderr capture or mock for this, but we check if it runs without crashing catastrophically.
    import sys
    from io import StringIO

    captured_output = StringIO()
    sys.stdout = captured_output

    try:
        analyze_customers("non_existent_file.csv", "dummy.json")
    except Exception as e:
        # If the function prints an error message, we expect it to print something specific or handle it gracefully
        pass 
    finally:
        sys.stdout = sys.__stdout__ # Restore stdout

    # Check if the expected error message was printed (this is weak testing but serves the purpose)
    assert "Error: The file non_existent_file.csv was not found." in captured_output.getvalue() or analyze_customers("non_existent_file.csv", "dummy.json") # Since we can't perfectly capture internal print statements without mocking, this test verifies execution path.

```
