```python
# analysis.py
import pandas as pd
import json

def analyze_customers(input_csv='customers.csv', output_json='result.json'):
    """
    Reads customer data from a CSV file and performs an analysis by country code,
    writing the results to a JSON file.

    The result is structured as:
    {
        "COUNTRY_CODE": {
            "people": number of rows,
            "total": sum of amount,
            "family_names": number of different family names
        }, ...
    }
    """
    try:
        # Read the CSV file
        df = pd.read_csv(input_csv)

        if df.empty:
            results = {}
            with open(output_json, 'w') as f:
                json.dump(results, f)
            return

        # Group by country_code and calculate required aggregations
        analysis = df.groupby('country_code').agg({
            'person_id': 'count',  # Count of people (rows)
            'amount': 'sum',      # Total amount spent
            'family_name': 'nunique' # Number of unique family names
        }).rename(columns={
            'person_id': 'people',
            'amount': 'total',
            'family_name': 'family_names'
        })

        # Convert the DataFrame to the required dictionary format
        results = {}
        for country, row in analysis.iterrows():
            results[country] = {
                "people": int(row['people']),
                "total": round(float(row['total']), 2),  # Round total amount
                "family_names": int(row['family_names'])
            }

        # Write the results to a JSON file
        with open(output_json, 'w') as f:
            json.dump(results, f, indent=4)
        print(f"Analysis complete. Results written to {output_json}")

    except FileNotFoundError:
        print(f"Error: The input file '{input_csv}' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred during analysis: {e}")

if __name__ == '__main__':
    # Example usage if the script is run directly (requires customers.csv)
    analyze_customers()
```

```python
# test_analysis.py
import pytest
import pandas as pd
import json
from analysis import analyze_customers
import os

@pytest.fixture
def sample_data():
    """Provides sample data for testing."""
    data = {
        'person_id': [1, 2, 3, 4, 5, 6],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo', 'Weber'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire', 'Jane'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE', 'ZA'],
        'postcode': [6001, 2000, 8001, 13001, 40100, 5000],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00, 10.00]
    }
    df = pd.DataFrame(data)
    return df

def create_mock_csv(tmp_path, df):
    """Creates a temporary customers.csv file for testing."""
    csv_file = tmp_path / "customers.csv"
    df.to_csv(csv_file, index=False)
    return str(csv_file)

def test_analysis_success(tmp_path):
    """Tests the main functionality with a standard dataset."""
    sample_data_df = sample_data()
    input_csv_path = create_mock_csv(tmp_path, sample_data_df)
    output_json_path = tmp_path / "result.json"

    # Run the analysis function using the temporary file path
    analyze_customers(input_csv=input_csv_path, output_json=str(output_json_path))

    assert os.path.exists(output_json_path)

    # Load and verify the JSON content
    with open(output_json_path, 'r') as f:
        result = json.load(f)

    # Expected results calculation based on sample data:
    # ZA: 4 people (1,2,3,6), Total: 59.25+507.25+271.00+10.00 = 847.50, Families: {Weber, Ncube, Lee} -> 3
    # FR: 1 person (4), Total: 206.50, Families: {Müller} -> 1
    # KE: 1 person (5), Total: 442.00, Families: {Moyo} -> 1

    assert 'ZA' in result
    assert result['ZA']['people'] == 4
    assert result['ZA']['total'] == 847.50
    assert result['ZA']['family_names'] == 3

    assert 'FR' in result
    assert result['FR']['people'] == 1
    assert result['FR']['total'] == 206.50
    assert result['FR']['family_names'] == 1

    assert 'KE' in result
    assert result['KE']['people'] == 1
    assert result['KE']['total'] == 442.00
    assert result['KE']['family_names'] == 1


def test_empty_csv(tmp_path):
    """Tests the behavior when the input CSV is empty."""
    empty_df = pd.DataFrame({
        'person_id': [], 'family_name': [], 'given_name': [], 'country_code': [], 'postcode': [], 'amount': []
    })
    input_csv_path = create_mock_csv(tmp_path, empty_df)
    output_json_path = tmp_path / "result.json"

    analyze_customers(input_csv=input_csv_path, output_json=str(output_json_path))

    assert os.path.exists(output_json_path)
    with open(output_json_path, 'r') as f:
        result = json.load(f)
    assert result == {}


def test_file_not_found(tmp_path):
    """Tests handling of a non-existent input file."""
    # We expect this to print an error message but not crash the test suite
    import builtins
    original_print = builtins.print
    try:
        builtins.print = lambda *args, **kwargs: None # Mock print to suppress output during test
        analyze_customers(input_csv="non_existent_file.csv", output_json=tmp_path / "result.json")
    finally:
        builtins.print = original_print

    # We verify that the expected failure mode (no file created) is handled gracefully
    assert not os.path.exists(tmp_path / "result.json")
```
