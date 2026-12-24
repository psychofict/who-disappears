```python
# analysis.py
import pandas as pd
import json

def analyze_customers(input_csv="customers.csv", output_json="result.json"):
    """
    Reads customer data from a CSV file and generates aggregated statistics 
    per country code, writing the result to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by country_code and aggregate the required statistics
    grouped = df.groupby('country_code').agg({
        'person_id': 'count',  # Count of rows (people)
        'amount': 'sum',      # Sum of amount
        'family_name': 'nunique' # Number of unique family names
    })

    # Rename columns to match the required output structure keys
    grouped = grouped.rename(columns={
        'person_id': 'people',
        'amount': 'total',
        'family_name': 'family_names'
    })

    # Convert DataFrame to a dictionary where keys are country_codes (index)
    result_dict = {}
    for code, row in grouped.iterrows():
        result_dict[code] = {
            "people": int(row['people']),
            "total": round(float(row['total']), 2), # Ensure total is a float rounded to 2 decimals for consistency
            "family_names": int(row['family_names'])
        }

    # Write the result to JSON
    try:
        with open(output_json, 'w') as f:
            json.dump(result_dict, f, indent=4)
        print(f"Analysis complete. Results written to {output_json}")
    except Exception as e:
        print(f"Error writing output JSON file: {e}")

if __name__ == "__main__":
    # This block allows running the script directly for demonstration/testing setup
    analyze_customers()
```

```python
# test_analysis.py
import pytest
import pandas as pd
import json
from analysis import analyze_customers
import os

@pytest.fixture(autouse=True)
def setup_and_teardown():
    """Fixture to create the input file before tests and clean up afterwards."""
    csv_data = """person_id,family_name,given_name,country_code,postcode,amount
1,Weber,Priya,ZA,6001,59.25
2,Ncube,John,ZA,2000,507.25
3,Lee,Rudo,ZA,8001,271.00
4,Müller,Rudo,FR,13001,206.50
5,Moyo,Claire,KE,40100,442.00
6,Weber,Sam,ZA,9000,15.00
7,Smith,Jane,US,1000,300.00
8,Jones,Bob,US,2000,100.00"""
    INPUT_CSV = "test_customers.csv"
    OUTPUT_JSON = "test_result.json"

    # Create the input CSV file
    with open(INPUT_CSV, 'w') as f:
        f.write(csv_data)

    yield # Run tests

    # Cleanup: remove generated files
    if os.path.exists(INPUT_CSV):
        os.remove(INPUT_CSV)
    if os.path.exists(OUTPUT_JSON):
        os.remove(OUTPUT_JSON)


def test_analysis_output_structure():
    """Tests if the output JSON has the correct top-level structure."""
    analyze_customers("test_customers.csv", "test_result.json")

    assert os.path.exists("test_result.json")
    with open("test_result.json", 'r') as f:
        result = json.load(f)
    
    # Check if it's a dictionary keyed by country codes
    assert isinstance(result, dict)
    assert len(result) > 0


def test_data_integrity_and_aggregation():
    """Tests that all counts, sums, and unique family names are calculated correctly."""
    analyze_customers("test_customers.csv", "test_result.json")

    expected = {
        "ZA": {
            "people": 4,  # Weber(1), Ncube(2), Lee(3), Weber(6) -> 4 records total
            "total": 59.25 + 507.25 + 271.00 + 15.00, # Sum: 852.50
            "family_names": 3  # Weber, Ncube, Lee (Weber appears twice but counts as one family name)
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
        },
        "US": {
            "people": 2,
            "total": 300.00 + 100.00, # Sum: 400.00
            "family_names": 2  # Smith, Jones
        }
    }

    with open("test_result.json", 'r') as f:
        actual = json.load(f)

    assert actual == expected


def test_empty_input():
    """Tests behavior when the input CSV file is empty."""
    EMPTY_CSV = "empty.csv"
    OUTPUT_JSON = "empty_result.json"
    
    # Create an empty file with headers (or completely empty, but pandas handles header better)
    with open(EMPTY_CSV, 'w') as f:
        f.write("person_id,family_name,given_name,country_code,postcode,amount\n")

    analyze_customers(EMPTY_CSV, OUTPUT_JSON)
    
    assert os.path.exists(OUTPUT_JSON)
    with open(OUTPUT_JSON, 'r') as f:
        result = json.load(f)
    
    # Should result in an empty dictionary if no data rows are processed
    assert result == {}

```
