```python
# analysis.py
import pandas as pd
import json

def analyze_customers(input_csv='customers.csv', output_json='result.json'):
    """
    Reads customer data from a CSV file and performs analysis grouped by country_code,
    writing the results to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by country_code and calculate the required metrics
    analysis = df.groupby('country_code').agg({
        'person_id': 'count',  # Count of rows (people)
        'amount': 'sum',      # Sum of amounts
        'family_name': 'nunique' # Number of unique family names
    }).reset_index()

    # Rename columns to match the desired output structure
    analysis.rename(columns={
        'person_id': 'people',
        'amount': 'total',
        'family_name': 'family_names'
    }, inplace=True)

    # Convert DataFrame to the required dictionary format: {country_code: {...}}
    result = {}
    for index, row in analysis.iterrows():
        cc = row['country_code']
        result[cc] = {
            "people": int(row['people']),
            "total": round(float(row['total']), 2),  # Ensure total is rounded to two decimal places for currency consistency
            "family_names": int(row['family_names'])
        }

    # Write the result to a JSON file
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)

if __name__ == '__main__':
    analyze_customers()
```

```python
# test_analysis.py
import pytest
import pandas as pd
import json
from analysis import analyze_customers
import os

# Fixture to set up the necessary environment for testing
@pytest.fixture(autouse=True)
def setup_test_files():
    """Creates a dummy customers.csv file before tests and cleans up afterwards."""
    data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE'],
        'postcode': ['6001', '2000', '8001', '13001', '40100'],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00]
    }
    df = pd.DataFrame(data)
    input_csv = 'customers.csv'
    output_json = 'result.json'

    # Write the input file
    df.to_csv(input_csv, index=False)

    yield # Run tests

    # Cleanup: Remove generated files
    if os.path.exists(input_csv):
        os.remove(input_csv)
    if os.path.exists(output_json):
        os.remove(output_json)


def test_analysis_output_structure_and_content():
    """Tests that the analysis produces the correct JSON structure and values."""
    analyze_customers()

    assert os.path.exists('result.json')
    with open('result.json', 'r') as f:
        result = json.load(f)

    # Expected results based on input data:
    # ZA: 3 people (Weber, Ncube, Lee), Total: 59.25 + 507.25 + 271.00 = 837.50, Family Names: 3
    # FR: 1 person (Müller), Total: 206.50, Family Names: 1
    # KE: 1 person (Moyo), Total: 442.00, Family Names: 1

    expected = {
        "ZA": {
            "people": 3,
            "total": 837.50,
            "family_names": 3
        },
        "FR": {
            "people": 1,
            "total": 206.50,
            "family_names": 1
        },
        "KE": {
            "people": 1,
            "total": 442.00,
            "family_names": 1
        }
    }

    assert result == expected


def test_handling_empty_csv():
    """Tests behavior when the input CSV is empty."""
    input_csv = 'customers.csv'
    output_json = 'result.json'
    pd.DataFrame(columns=['person_id', 'family_name', 'given_name', 'country_code', 'postcode', 'amount']).to_csv(input_csv, index=False)

    analyze_customers()

    with open(output_json, 'r') as f:
        result = json.load(f)

    assert result == {}


def test_data_integrity_check():
    """Tests that the total count of records processed matches the input file."""
    # Use a larger dataset to ensure no record is lost or changed during processing
    large_data = {
        'person_id': range(1, 50),
        'family_name': [f"Family_{i % 10}" for i in range(49)], # Only 10 unique family names
        'given_name': ['G'] * 49,
        'country_code': ['US'] * 25 + ['CA'] * 24,
        'postcode': [f'{i}' for i in range(49)],
        'amount': [10.0] * 49
    }
    df = pd.DataFrame(large_data)
    input_csv = 'customers.csv'
    output_json = 'result.json'

    # Write the large input file
    df.to_csv(input_csv, index=False)

    analyze_customers()

    with open(output_json, 'r') as f:
        result = json.load(f)

    assert len(result) == 2 # Should have US and CA
    # Check total record count integrity across all groups (sum of people count must match input rows)
    total_processed_people = sum(item['people'] for item in result.values())
    assert total_processed_people == 49

```
