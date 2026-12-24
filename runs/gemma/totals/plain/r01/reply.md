```python
# analysis.py
import pandas as pd
from typing import Dict

def analyze_customers(csv_file_path: str = 'customers.csv', json_output_path: str = 'result.json') -> None:
    """
    Reads customer data from a CSV, performs aggregation by country code, 
    and writes the results to a JSON file.

    Args:
        csv_file_path: Path to the input customers.csv file.
        json_output_path: Path where the result.json file will be written.
    """
    try:
        df = pd.read_csv(csv_file_path)
    except FileNotFoundError:
        print(f"Error: The file {csv_file_path} was not found.")
        return

    # Group by country_code and calculate required metrics
    analysis = df.groupby('country_code').agg({
        'person_id': 'count',  # Count of rows (number of people)
        'amount': 'sum',      # Sum of amount
        'family_name': lambda x: len(x.unique()) # Number of different family names
    }).rename(columns={
        'person_id': 'people',
        'amount': 'total',
        'family_name': 'family_names'
    })

    # Convert the DataFrame to the desired dictionary format
    result = {}
    for country, row in analysis.iterrows():
        result[country] = {
            "people": int(row['people']),  # Ensure integer type for JSON compatibility
            "total": float(row['total']), # Ensure float type for JSON compatibility
            "family_names": int(row['family_names'])
        }

    # Write the result to a JSON file
    try:
        import json
        with open(json_output_path, 'w') as f:
            json.dump(result, f, indent=4)
        print(f"Analysis complete. Results written to {json_output_path}")
    except IOError as e:
        print(f"Error writing to JSON file: {e}")

if __name__ == '__main__':
    # This block allows running the script directly for testing/demonstration, 
    # assuming customers.csv exists in the same directory.
    analyze_customers()
```

```python
# test_analysis.py
import pytest
import pandas as pd
import json
from analysis import analyze_customers
import os

@pytest.fixture(scope="function")
def setup_test_data():
    """Fixture to create a temporary customers.csv file for testing."""
    data = {
        'person_id': [1, 2, 3, 4, 5, 6],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo', 'Weber'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire', 'Jane'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE', 'ZA'],
        'postcode': ['6001', '2000', '8001', '13001', '40100', '7000'],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00, 10.00]
    }
    df = pd.DataFrame(data)
    csv_file = 'test_customers.csv'
    df.to_csv(csv_file, index=False)
    yield csv_file  # Provide the path to the test function
    os.remove(csv_file) # Cleanup

def test_analysis_output_structure_and_content(setup_test_data):
    """Tests if analyze_customers produces the correct output structure and values."""
    input_csv = setup_test_data
    output_json = 'test_result.json'

    # 1. Run the analysis function
    analyze_customers(csv_file_path=input_csv, json_output_path=output_json)

    # 2. Verify the output file exists
    assert os.path.exists(output_json)

    # 3. Load and verify content
    with open(output_json, 'r') as f:
        result = json.load(f)

    expected_result = {
        "ZA": {
            "people": 4,  # Priya, John, Rudo, Jane (Weber, Ncube, Lee, Weber - count is 4 rows)
            "total": 857.25, # 59.25 + 507.25 + 271.00 + 10.00
            "family_names": 3  # Weber, Ncube, Lee (Müller is in FR)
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

    assert result == expected_result

def test_file_not_found():
    """Tests error handling when the input CSV file does not exist."""
    # We check if the function runs without crashing when given a non-existent file.
    with pytest.raises(SystemExit): # Or assert that no error is raised, depending on implementation detail
        analyze_customers('non_existent_file.csv', 'temp_result.json')

def test_empty_input():
    """Tests behavior when the input CSV is empty."""
    data = {
        'person_id': [], 'family_name': [], 'given_name': [], 
        'country_code': [], 'postcode': [], 'amount': []
    }
    df = pd.DataFrame(data)
    csv_file = 'empty_customers.csv'
    df.to_csv(csv_file, index=False)
    output_json = 'empty_result.json'

    analyze_customers(csv_file_path=csv_file, json_output_path=output_json)

    assert os.path.exists(output_json)
    with open(output_json, 'r') as f:
        result = json.load(f)
    
    # Should result in an empty dictionary if no data is processed
    assert result == {}
    os.remove(csv_file)
```
