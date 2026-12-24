```python
import pandas as pd

def analyze_customers(input_csv="customers.csv", output_json="result.json"):
    """
    Reads customer data from a CSV file and writes aggregated statistics to a JSON file.

    The aggregation is performed per 'country_code'. Each entry in the resulting 
    JSON object contains:
    - "people": The total number of customers from that country.
    - "total": The sum of 'amount' for all customers from that country.
    - "family_names": The count of unique 'family_name's in that country.

    Args:
        input_csv (str): Path to the input CSV file.
        output_json (str): Path where the result JSON will be written.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by country_code and perform aggregations
    grouped = df.groupby('country_code').agg({
        'person_id': 'count',  # Count of people (ensures no record loss for counting)
        'amount': 'sum',      # Sum of amounts
        'family_name': 'nunique' # Number of unique family names
    }).reset_index()

    # Rename columns to match the required output structure keys
    grouped.rename(columns={
        'person_id': 'people',
        'amount': 'total',
        'family_name': 'family_names'
    }, inplace=True)

    # Convert DataFrame to dictionary keyed by country_code (the index of the grouped data)
    result_dict = {}
    for index, row in grouped.iterrows():
        country_code = index
        result_dict[country_code] = {
            "people": int(row['people']),
            "total": float(row['total']),
            "family_names": int(row['family_names'])
        }

    # Write the result to JSON file
    pd.Series(result_dict).to_json(output_json, orient="index")
    print(f"Analysis complete. Results written to {output_json}")


if __name__ == '__main__':
    # Create a dummy customers.csv for testing purposes if it doesn't exist
    try:
        pd.read_csv("customers.csv")
    except FileNotFoundError:
        print("Creating dummy customers.csv...")
        data = {
            'person_id': [1, 2, 3, 4, 5],
            'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo'],
            'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire'],
            'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE'],
            'postcode': [6001, 2000, 8001, '13001', '40100'],
            'amount': [59.25, 507.25, 271.00, 206.50, 442.00]
        }
        dummy_df = pd.DataFrame(data)
        dummy_df.to_csv("customers.csv", index=False)
        print("Dummy file created.")

    analyze_customers()
```

```python
import pytest
import pandas as pd
import json
from analysis import analyze_customers

# Fixture to create a standard customers.csv for testing
@pytest.fixture(scope="module")
def setup_test_data():
    """Sets up the input CSV and returns expected output."""
    input_file = "test_customers.csv"
    output_file = "result.json"

    # Test Case 1: Provided example data structure
    data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE'],
        'postcode': [6001, 2000, 8001, '13001', '40100'],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00]
    }
    df = pd.DataFrame(data)
    df.to_csv(input_file, index=False)

    # Expected result calculation:
    # ZA: People=3 (1, 2, 3), Total = 59.25 + 507.25 + 271.00 = 1037.50, Names = 3 (Weber, Ncube, Lee)
    # FR: People=1 (4), Total = 206.50, Names = 1 (Müller)
    # KE: People=1 (5), Total = 442.00, Names = 1 (Moyo)

    expected_output = {
        "ZA": {"people": 3, "total": 1037.50, "family_names": 3},
        "FR": {"people": 1, "total": 206.50, "family_names": 1},
        "KE": {"people": 1, "total": 442.00, "family_names": 1}
    }

    return input_file, output_file, expected_output

def test_analysis_execution(setup_test_data):
    """Tests if the analysis function runs and produces a file."""
    input_csv, output_json, _ = setup_test_data()
    # We must call the function using the specific test filename, not the default one
    analyze_customers(input_csv=input_csv, output_json="result.json")

def test_output_content(setup_test_data):
    """Tests if the generated result.json matches the expected structure and values."""
    input_csv, output_json, expected = setup_test_data()
    # Run analysis first
    analyze_customers(input_csv=input_csv, output_json=output_json)

    # Load the result
    with open(output_json, 'r') as f:
        actual = json.load(f)

    # Check structure and values against expected dictionary
    assert actual == expected

def test_zero_records():
    """Tests behavior when input CSV is empty."""
    input_file = "empty_test.csv"
    output_file = "empty_result.json"
    pd.DataFrame(columns=['person_id', 'family_name', 'given_name', 'country_code', 'postcode', 'amount']).to_csv(input_file, index=False)

    analyze_customers(input_csv=input_file, output_json=output_file)

    with open(output_file, 'r') as f:
        actual = json.load(f)
    
    # Expected result for empty input is an empty dictionary
    assert actual == {}

def test_data_integrity_check():
    """
    Verifies that the sum of people counted in the JSON equals the total number 
    of rows in the input CSV, ensuring no records were lost or duplicated.
    """
    input_file = "integrity_test.csv"
    output_file = "integrity_result.json"

    # Create a test file with known row count
    known_count = 10
    data = {f'person_{i}': [i] for i in range(known_count)}
    df = pd.DataFrame({
        'person_id': list(range(1, known_count + 1)),
        'family_name': ['A'] * known_count,
        'given_name': ['B'] * known_count,
        'country_code': ['US'] * known_count,
        'postcode': [0] * known_count,
        'amount': [1.0] * known_count
    })
    df.to_csv(input_file, index=False)

    # Run analysis
    analyze_customers(input_csv=input_file, output_json=output_file)

    # Load result
    with open(output_file, 'r') as f:
        actual = json.load(f)

    # Check the total count across all countries aggregated in the JSON
    total_people_in_result = sum(data['people'] for data in actual.values())
    
    assert total_people_in_result == known_count, "Total number of people found in result does not match input record count."

```
