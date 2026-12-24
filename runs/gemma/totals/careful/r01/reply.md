Here are the two requested files: `analysis.py` and `test_analysis.py`.

### `analysis.py`

```python
import pandas as pd
import json
from typing import Dict, Any

def analyze_customers(input_filepath: str = 'customers.csv', output_filepath: str = 'result.json'):
    """
    Reads customer data from a CSV file, aggregates statistics by country code, 
    and writes the results to a JSON file.

    The resulting structure is keyed by country_code, and each value contains:
    - "people": total number of customers in that country.
    - "total": sum of the 'amount' for all customers in that country.
    - "family_names": count of unique family names in that country.

    Args:
        input_filepath (str): Path to the input CSV file.
        output_filepath (str): Path where the resulting JSON file will be written.
    """
    try:
        # Read the CSV, ensuring 'amount' is treated as a numeric type
        df = pd.read_csv(input_filepath)
    except FileNotFoundError:
        print(f"Error: Input file not found at {input_filepath}")
        return

    if df.empty:
        results = {}
    else:
        # Group by country_code and perform aggregations
        grouped = df.groupby('country_code')

        analysis_data = {}
        for country, group in grouped:
            total_people = len(group)
            total_amount = float(group['amount'].sum())
            unique_family_names = group['family_name'].nunique()

            analysis_data[country] = {
                "people": total_people,
                "total": round(total_amount, 2),  # Rounding to two decimal places for currency representation
                "family_names": unique_family_names
            }
        results = analysis_data

    # Write the final dictionary to a JSON file
    try:
        with open(output_filepath, 'w') as f:
            json.dump(results, f, indent=4)
        print(f"Analysis complete. Results written to {output_filepath}")
    except IOError as e:
        print(f"Error writing output file: {e}")

if __name__ == '__main__':
    # Example usage (requires customers.csv to exist in the same directory)
    analyze_customers()
```

### `test_analysis.py`

```python
import pytest
import pandas as pd
import json
import os
from analysis import analyze_customers

@pytest.fixture(scope="module")
def setup_files():
    """Fixture to create a dummy customers.csv for testing."""
    data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE'],
        'postcode': ['6001', '2000', '8001', '13001', '40100'],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00]
    }
    df = pd.DataFrame(data)
    input_path = 'test_customers.csv'
    output_path = 'test_result.json'

    # Create the input file
    df.to_csv(input_path, index=False)
    yield input_path, output_path

    # Cleanup: Remove created files after tests run
    if os.path.exists(input_path):
        os.remove(input_path)
    if os.path.exists(output_path):
        os.remove(output_path)

def test_analysis_logic(setup_files):
    """Tests the core functionality of analyze_customers using a controlled input."""
    input_path, output_path = setup_files
    
    # Run the analysis function
    analyze_customers(input_filepath=input_path, output_filepath=output_path)

    # Check if the output file exists
    assert os.path.exists(output_path)

    # Load and validate the JSON result
    with open(output_path, 'r') as f:
        result = json.load(f)

    # --- Expected Output Calculation based on setup data ---
    # ZA: 3 people (Weber, Ncube, Lee). Total amount: 59.25 + 507.25 + 271.00 = 837.50. Unique names: 3
    # FR: 1 person (Müller). Total amount: 206.50. Unique names: 1
    # KE: 1 person (Moyo). Total amount: 442.00. Unique names: 1

    expected_result = {
        "ZA": {"people": 3, "total": 837.50, "family_names": 3},
        "FR": {"people": 1, "total": 206.50, "family_names": 1},
        "KE": {"people": 1, "total": 442.00, "family_names": 1}
    }

    # Assert that the generated result matches the expected result exactly
    assert result == expected_result

def test_empty_input():
    """Tests behavior when customers.csv is empty."""
    input_path = 'empty_customers.csv'
    output_path = 'empty_result.json'
    
    # Create an empty CSV with headers
    pd.DataFrame(columns=['person_id', 'family_name', 'given_name', 'country_code', 'postcode', 'amount']).to_csv(input_path, index=False)

    analyze_customers(input_filepath=input_path, output_filepath=output_path)
    
    assert os.path.exists(output_path)
    with open(output_path, 'r') as f:
        result = json.load(f)
    
    # An empty input should result in an empty dictionary
    assert result == {}

def test_file_not_found():
    """Tests error handling when the input file does not exist."""
    import builtins
    # Capture stdout to check if the error message is printed
    with builtins.patch('sys.stdout', new=builtins.StringIO()) as fake_out:
        analyze_customers(input_filepath="non_existent_file.csv", output_filepath="should_not_be_written.json")
        output = fake_out.getvalue()
    
    assert "Error: Input file not found" in output

```
