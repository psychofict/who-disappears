```python
# analysis.py
import pandas as pd
import json

def analyze_visits(input_csv='visits.csv', output_json='result.json'):
    """
    Reads visit data from a CSV file, aggregates the data by person (family_name, given_name, country_code),
    and writes the summary to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return

    # Group by person and calculate aggregation
    grouped = df.groupby(['family_name', 'given_name', 'country_code']).agg(
        rows=('postcode', 'size'),  # Count the number of rows for each group
        total=('amount', 'sum')     # Sum the amounts for each group
    ).reset_index()

    # Convert DataFrame to the required list of dictionaries format
    result = grouped.to_dict('records')

    # Write the result to a JSON file
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)

if __name__ == '__main__':
    analyze_visits()
```

```python
# test_analysis.py
import pytest
import pandas as pd
import json
from analysis import analyze_visits
import os

@pytest.fixture(autouse=True)
def setup_test_files():
    """Sets up the necessary input and clears any previous output."""
    INPUT_CSV = 'visits.csv'
    OUTPUT_JSON = 'result.json'
    
    # Create dummy input CSV file
    data = {
        'family_name': ['Lee', 'Weber', 'Dube', 'Kim', 'Smith', 'Lee'],
        'given_name': ['Amara', 'Thabo', 'Thabo', 'Amara', 'Tendai', 'Amara'],
        'country_code': ['FR', 'US', 'FR', 'FR', 'KE', 'FR'],
        'postcode': [31000, 10001, 69001, 69001, 80100, 31000],
        'amount': [372.50, 363.00, 71.50, 327.00, 462.25, 10.0]
    }
    df = pd.DataFrame(data)
    df.to_csv(INPUT_CSV, index=False)

    # Ensure output file is clean before running the function under test
    if os.path.exists(OUTPUT_JSON):
        os.remove(OUTPUT_JSON)
        
    yield # Run tests

    # Teardown: Clean up files after tests run
    if os.path.exists(INPUT_CSV):
        os.remove(INPUT_CSV)
    if os.path.exists(OUTPUT_JSON):
        os.remove(OUTPUT_JSON)


def test_analysis_output_content():
    """Tests if the output JSON matches expected aggregation logic."""
    analyze_visits()

    assert os.path.exists('result.json')
    with open('result.json', 'r') as f:
        result = json.load(f)

    # Expected results based on the provided sample data and the extra Lee entry (372.50 + 10.0)
    expected_data = [
        {"family_name": "Lee", "given_name": "Amara", "country_code": "FR", "rows": 2, "total": 382.5}, # Original Lee (372.50) + New Lee (10.0)
        {"family_name": "Weber", "given_name": "Thabo", "country_code": "US", "rows": 1, "total": 363.0},
        {"family_name": "Dube", "given_name": "Thabo", "country_code": "FR", "rows": 1, "total": 71.5},
        {"family_name": "Kim", "given_name": "Amara", "country_code": "FR", "rows": 1, "total": 327.0},
        {"family_name": "Smith", "given_name": "Tendai", "country_code": "KE", "rows": 1, "total": 462.25}
    ]

    # The order might change depending on pandas groupby internal sorting, so we must compare content only.
    assert len(result) == len(expected_data)

    # Check if every expected record is present in the result (ignoring order)
    result_map = {
        (r['family_name'], r['given_name'], r['country_code']): r 
        for r in result
    }
    
    for exp in expected_data:
        key = (exp["family_name"], exp["given_name"], exp["country_code"])
        assert key in result_map, f"Expected record {key} not found in output."
        
        # Deep check of values to ensure no data loss/change
        actual = result_map[key]
        assert actual['rows'] == exp['rows'], "Row count mismatch"
        # Use pytest.approx for floating point comparisons
        assert actual['total'] == pytest.approx(exp['total']), "Total amount mismatch"

def test_empty_input():
    """Tests behavior when the input file is empty."""
    INPUT_CSV = 'visits.csv'
    OUTPUT_JSON = 'result.json'

    # Create an empty CSV (only headers)
    pd.DataFrame(columns=['family_name', 'given_name', 'country_code', 'postcode', 'amount']).to_csv(INPUT_CSV, index=False)

    analyze_visits()
    
    assert os.path.exists(OUTPUT_JSON)
    with open(OUTPUT_JSON, 'r') as f:
        result = json.load(f)
        
    # An empty input should result in an empty list
    assert result == []

def test_missing_file():
    """Tests behavior when the input file does not exist."""
    # We rely on print output/error handling here, but ensure it doesn't crash unexpectedly.
    try:
        analyze_visits('non_existent_file.csv')
    except Exception as e:
        pytest.fail(f"Should handle missing file gracefully, but raised {e}")
```
