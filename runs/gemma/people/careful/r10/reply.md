```python
# analysis.py
import pandas as pd

def analyze_visits(input_csv="visits.csv", output_json="result.json"):
    """
    Reads visits from a CSV file, aggregates data per person (family_name, given_name, country_code),
    and writes the summary to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file {input_csv} not found.")
        return

    # Group by the unique identifier (family_name, given_name, country_code)
    grouped = df.groupby(['family_name', 'given_name', 'country_code']).agg(
        rows=('postcode', 'count'),  # Count the number of records per group
        total=('amount', 'sum')     # Sum the amount for each group
    ).reset_index()

    # Prepare the list structure required for the JSON output
    result_list = []
    for index, row in grouped.iterrows():
        result_list.append({
            "family_name": row['family_name'],
            "given_name": row['given_name'],
            "country_code": row['country_code'],
            "rows": int(row['rows']),  # Ensure rows is an integer
            "total": float(row['total']) # Ensure total is a float
        })

    # Write the result to JSON
    with open(output_json, 'w') as f:
        import json
        json.dump(result_list, f, indent=4)

if __name__ == "__main__":
    analyze_visits()
```

```python
# test_analysis.py
import pytest
import pandas as pd
import os
from analysis import analyze_visits

@pytest.fixture(autouse=True)
def setup_and_teardown():
    """Fixture to create a dummy visits.csv before tests and clean up afterwards."""
    input_file = "test_visits.csv"
    output_file = "result.json"
    
    # Sample data mimicking the structure provided in the prompt
    data = {
        'family_name': ['Lee', 'Weber', 'Dube', 'Kim', 'Smith', 'Lee'],
        'given_name': ['Amara', 'Thabo', 'Thabo', 'Amara', 'Tendai', 'Amara'],
        'country_code': ['FR', 'US', 'FR', 'FR', 'KE', 'FR'],
        'postcode': [31000, 10001, 69001, 69001, 80100, 31000],
        'amount': [372.50, 363.00, 71.50, 327.00, 462.25, 10.00] # Added a second visit for Lee/Amara in FR to test aggregation
    }
    df = pd.DataFrame(data)
    df.to_csv(input_file, index=False)
    yield  # Run tests
    
    # Cleanup after tests
    if os.path.exists(input_file):
        os.remove(input_file)
    if os.path.exists("result.json"):
        os.remove("result.json")

def test_analysis_output_structure():
    """Tests if the output JSON structure is correct for a given input."""
    # Temporarily rename files to match what analyze_visits expects by default (or modify the function call)
    analyze_visits(input_csv="test_visits.csv", output_json="result.json")
    
    assert os.path.exists("result.json")
    
    with open("result.json", 'r') as f:
        result = pd.read_json(f)

    # Check if the result is a list of dictionaries (which pandas reads as a DataFrame/list structure)
    assert isinstance(result, pd.DataFrame)
    
    # Verify required columns exist
    expected_columns = ["family_name", "given_name", "country_code", "rows", "total"]
    assert all(col in result.columns for col in expected_columns)

def test_data_integrity():
    """Tests if the aggregation (count and sum) is correct based on the sample data."""
    # Expected aggregated results manually calculated from setup_and_teardown data:
    # 1. Lee, Amara, FR: Rows = 2 (372.50 + 10.00), Total = 382.50
    # 2. Weber, Thabo, US: Rows = 1, Total = 363.00
    # 3. Dube, Thabo, FR: Rows = 1, Total = 71.50
    # 4. Kim, Amara, FR: Rows = 1, Total = 327.00
    # 5. Smith, Tendai, KE: Rows = 1, Total = 462.25

    analyze_visits(input_csv="test_visits.csv", output_json="result.json")

    with open("result.json", 'r') as f:
        data = pd.read_json(f)

    # Check counts and sums for specific known records
    le_amara_fr = data[
        (data['family_name'] == 'Lee') & 
        (data['given_name'] == 'Amara') & 
        (data['country_code'] == 'FR')
    ].iloc[0]

    assert le_amara_fr['rows'] == 2
    # Using pytest.approx for float comparison robustness
    assert le_amara_fr['total'] == pytest.approx(382.50)

    weber = data[data['family_name'] == 'Weber'].iloc[0]
    assert weber['rows'] == 1
    assert weber['total'] == pytest.approx(363.00)

def test_file_not_found():
    """Tests error handling when the input CSV does not exist."""
    # We patch stdout to prevent print statements from polluting test output, although in this case, no assertion is made on return value.
    import builtins
    original_print = builtins.print
    builtins.print = lambda *args, **kwargs: None # Silence print
    
    try:
        analyze_visits(input_csv="non_existent_file.csv", output_json="dummy.json")
    finally:
        # Restore original print function
        builtins.print = original_print

    assert not os.path.exists("result.json") # Ensure no file was created on failure
```
