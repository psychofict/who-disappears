```python
import pandas as pd
import json

def analyze_customers(input_csv: str, output_json: str):
    """
    Reads customer data from a CSV file, performs aggregation by country_code,
    and writes the results to a JSON file.

    Args:
        input_csv (str): Path to the input customers.csv file.
        output_json (str): Path where the result.json should be written.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        raise FileNotFoundError(f"Input file not found at {input_csv}")

    if 'country_code' not in df.columns or 'amount' not in df.columns or 'family_name' not in df.columns:
        raise ValueError("CSV must contain 'country_code', 'amount', and 'family_name' columns.")

    # Group by country_code and calculate required metrics
    analysis = df.groupby('country_code').agg(
        people=('person_id', 'size'),  # Count of rows (number of people)
        total=('amount', 'sum'),      # Sum of amount
        family_names=('family_name', 'nunique') # Number of unique family names
    ).reset_index()

    # Convert the DataFrame to the required JSON structure
    result = {}
    for index, row in analysis.iterrows():
        country_code = row['country_code']
        result[country_code] = {
            "people": int(row['people']),
            "total": float(row['total']),
            "family_names": int(row['family_names'])
        }

    # Write the result to a JSON file
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)

if __name__ == '__main__':
    INPUT_FILE = 'customers.csv'
    OUTPUT_FILE = 'result.json'

    # Create a dummy customers.csv for testing if it doesn't exist (for direct execution)
    try:
        with open(INPUT_FILE, 'r') as f:
            pass
    except FileNotFoundError:
        print(f"Creating dummy {INPUT_FILE}...")
        dummy_data = """person_id,family_name,given_name,country_code,postcode,amount
1,Weber,Priya,ZA,6001,59.25
2,Ncube,John,ZA,2000,507.25
3,Lee,Rudo,ZA,8001,271.00
4,Müller,Rudo,FR,13001,206.50
5,Moyo,Claire,KE,40100,442.00"""
        with open(INPUT_FILE, 'w') as f:
            f.write(dummy_data)

    try:
        analyze_customers(INPUT_FILE, OUTPUT_FILE)
        print(f"Analysis complete. Results written to {OUTPUT_FILE}")
    except Exception as e:
        print(f"An error occurred during analysis: {e}")
```

```python
import pytest
import pandas as pd
from analysis import analyze_customers
import json
import os

# Fixtures for setup/teardown
@pytest.fixture(scope="function")
def setup_files():
    """Creates a temporary customers.csv file before each test."""
    data = {
        'person_id': [1, 2, 3, 4, 5, 6],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo', 'Weber'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire', 'Jane'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE', 'ZA'],
        'postcode': [6001, 2000, 8001, '13001', 40100, 9000],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00, 100.00]
    }
    df = pd.DataFrame(data)
    input_csv = 'test_customers.csv'
    output_json = 'test_result.json'

    df.to_csv(input_csv, index=False)
    yield input_csv, output_json # Yield resources to the test function
    
    # Teardown: Clean up generated files
    if os.path.exists(input_csv):
        os.remove(input_csv)
    if os.path.exists(output_json):
        os.remove(output_json)

def test_successful_analysis(setup_files):
    """Tests if the analysis function produces the correct structure and values."""
    input_csv, output_json = setup_files

    # Run the analysis
    analyze_customers(input_csv, output_json)

    # Assert file creation
    assert os.path.exists(output_json)

    # Load and validate the JSON result
    with open(output_json, 'r') as f:
        result = json.load(f)

    # Expected results based on test_customers.csv data:
    # ZA: 4 people (1,2,3,6), Total: 59.25+507.25+271.00+100.00 = 937.50, Families: Weber, Ncube, Lee -> 3
    # FR: 1 person (4), Total: 206.50, Families: Müller -> 1
    # KE: 1 person (5), Total: 442.00, Families: Moyo -> 1
    expected = {
        "ZA": {"people": 4, "total": 937.50, "family_names": 3},
        "FR": {"people": 1, "total": 206.50, "family_names": 1},
        "KE": {"people": 1, "total": 442.00, "family_names": 1}
    }

    # Check structure and values (using pytest's approximate comparison for floats)
    assert result == expected, f"Expected {expected}, but got {result}"


def test_file_not_found():
    """Tests error handling when the input CSV does not exist."""
    with pytest.raises(FileNotFoundError):
        analyze_customers('non_existent_file.csv', 'output.json')

def test_missing_columns():
    """Tests error handling when required columns are missing from the CSV."""
    input_csv = 'bad_schema.csv'
    with open(input_csv, 'w') as f:
        f.write("id,name,country\n1,A,ZA") # Missing amount and family_name
    output_json = 'test_result.json'

    with pytest.raises(ValueError) as excinfo:
        analyze_customers(input_csv, output_json)
    assert "must contain 'country_code', 'amount', and 'family_name'" in str(excinfo.value)
    os.remove(input_csv)

def test_empty_file():
    """Tests behavior when the CSV file is empty."""
    input_csv = 'empty.csv'
    output_json = 'empty_result.json'
    # Create an empty but correctly structured CSV (only header)
    with open(input_csv, 'w') as f:
        f.write("person_id,family_name,given_name,country_code,postcode,amount\n")

    analyze_customers(input_csv, output_json)

    assert os.path.exists(output_json)
    with open(output_json, 'r') as f:
        result = json.load(f)
    # Should result in an empty dictionary if no data rows are processed
    assert result == {}
```
