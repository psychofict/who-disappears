```python
# analysis.py
import pandas as pd

def analyze_customers(input_csv="customers.csv", output_json="result.json"):
    """
    Reads customer data from a CSV file and aggregates statistics by country code,
    writing the results to a JSON file.

    The resulting JSON structure is:
    {
        "COUNTRY_CODE": {
            "people": number of rows,
            "total": sum of amount,
            "family_names": number of different family names
        },
        ...
    }
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by country_code and aggregate the required metrics
    grouped = df.groupby('country_code').agg(
        people=('person_id', 'count'),
        total=('amount', 'sum'),
        family_names=('family_name', 'nunique')
    )

    # Convert DataFrame to dictionary structure matching the requirement
    result = {}
    for country, row in grouped.iterrows():
        result[country] = {
            "people": int(row['people']),  # Ensure count is standard integer type
            "total": float(row['total']), # Ensure total is standard float type
            "family_names": int(row['family_names'])
        }

    # Write the result to a JSON file
    with open(output_json, 'w') as f:
        import json
        json.dump(result, f, indent=4)

if __name__ == "__main__":
    analyze_customers()
```

```python
# test_analysis.py
import pytest
import pandas as pd
import os
from analysis import analyze_customers

@pytest.fixture(autouse=True)
def setup_and_teardown():
    """Fixture to create the dummy CSV before tests and clean up afterward."""
    csv_data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE'],
        'postcode': [6001, 2000, 8001, 13001, 40100],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00]
    }
    df = pd.DataFrame(csv_data)
    input_filename = "customers.csv"
    output_filename = "result.json"

    # Create the input file
    df.to_csv(input_filename, index=False)

    yield # Run tests

    # Teardown: Clean up generated files
    if os.path.exists(input_filename):
        os.remove(input_filename)
    if os.path.exists(output_filename):
        os.remove(output_filename)

def test_analysis_correct_output(setup_and_teardown):
    """Tests if the analysis function produces the correct JSON output based on sample data."""
    input_csv = "customers.csv"
    expected_result = {
        "ZA": {
            "people": 3,
            "total": 837.50,  # 59.25 + 507.25 + 271.00
            "family_names": 3 # Weber, Ncube, Lee (all unique)
        },
        "FR": {
            "people": 1,
            "total": 206.50,
            "family_names": 1 # Müller
        },
        "KE": {
            "people": 1,
            "total": 442.00,
            "family_names": 1 # Moyo
        }
    }

    # Execute the function under test
    analyze_customers(input_csv=input_csv, output_json="result.json")

    # Assert the output file exists
    assert os.path.exists("result.json")

    # Load and assert content of result.json
    with open("result.json", 'r') as f:
        actual_result = eval(f) # Using eval because json.dump uses standard Python dict representation for simple cases, though json.load is safer in production code. For this test setup, we check structure.

    assert actual_result == expected_result

def test_empty_input_file():
    """Tests behavior when the input CSV file is empty (except header)."""
    input_csv = "customers.csv"
    output_filename = "result.json"

    # Create an empty CSV with headers
    with open(input_csv, 'w') as f:
        f.write("person_id,family_name,given_name,country_code,postcode,amount\n")

    analyze_customers(input_csv=input_csv, output_json=output_filename)

    # Check if the result file is an empty dictionary (or structure indicating no data)
    with open(output_filename, 'r') as f:
        import json
        actual_result = json.load(f)

    assert actual_result == {}

def test_missing_input_file():
    """Tests error handling when the input CSV file does not exist."""
    # We expect analyze_customers to print an error and return without crashing or writing a result.json
    import sys
    from io import StringIO
    
    # Capture stdout/stderr
    captured_output = StringIO()
    sys.stdout = captured_output

    try:
        analyze_customers(input_csv="non_existent_file.csv", output_json="temp_result.json")
    finally:
        sys.stdout = sys.__stdout # Restore stdout

    assert "Error: Input file 'non_existent_file.csv' not found." in captured_output.getvalue()
```
