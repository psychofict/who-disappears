```python
import json
from collections import defaultdict

def analyze_visits(input_file="visits.csv", output_file="result.json"):
    """
    Reads visits.csv and aggregates data by person (family_name, given_name, country_code).
    Outputs result.json with the required structure.
    
    Structure: [{"family_name": ..., "given_name": ..., "country_code": ..., 
                  "rows": int, "total": float}, ...]
    """
    import pandas as pd
    
    # Read CSV file (skip header is default)
    df = pd.read_csv(input_file)

    # Group by family_name, given_name, country_code and aggregate rows count & sum amount
    grouped = df.groupby(['family_name', 'given_name', 'country_code'])['amount'].agg(
        row_count=('amount', 'count'), 
        total_amount=('amount', 'sum')
    ).reset_index()

    # Rename columns to match expected output format exactly
    result_list = []
    
    for _, row in grouped.iterrows():
        entry = {
            "family_name": row['family_name'],
            "given_name": row['given_name'],
            "country_code": row['country_code'],
            "rows": int(row['row_count']),  # Ensure it's an integer
            "total": float(row['total_amount'])  # Ensure it's a number (float)
        }
        result_list.append(entry)

    # Write to JSON file. Using indent for readability, but compact is also fine if needed.
    with open(output_file, 'w') as f:
        json.dump(result_list, f, indent=2)

if __name__ == "__main__":
    analyze_visits()
```

```python
import pytest
from analysis import analyze_visits
import pandas as pd
import json
import os

# Fixtures to prepare test environment if needed, though we can do inline for simplicity.

def get_original_data():
    """Helper to load and sort the original CSV data for comparison."""
    # We expect visits.csv exists in current directory or relative path based on analysis.py logic
    df = pd.read_csv("visits.csv")
    
    # Sort deterministically by family_name, given_name, country_code then amount descending 
    # (just to have a stable order if amounts were different, though aggregation is key)
    # Actually for row count check, any internal sort doesn't matter as long as we sum correctly.
    return df.sort_values(['family_name', 'given_name', 'country_code'])

def get_expected_result_from_csv():
    """Calculates the expected result directly from CSV to ensure no logic drift."""
    original_df = pd.read_csv("visits.csv")
    
    grouped = original_df.groupby(['family_name', 'given_name', 'country_code']).agg(
        rows=('amount', 'count'), 
        total=('amount', 'sum')
    ).reset_index()

    expected_list = []
    for _, row in grouped.iterrows():
        entry = {
            "family_name": str(row['family_name']), # Ensure string type matches CSV read usually, but float vs int?
            "given_name": str(row['given_name']),
            "country_code": str(row['country_code']),
            "rows": int(row['rows']),
            "total": float(row['total'])
        }
        expected_list.append(entry)
    return sorted(expected_list, key=lambda x: (x["family_name"], x["given_name"], x["country_code"]))

def test_aggregation_logic():
    """Test that analysis.py produces the correct aggregated data."""
    
    # Run the function under test. It writes to result.json in current dir based on default args if not passed, 
    # but our fixture or context might pass specific paths? The prompt implies standard execution.
    # Let's assume we run it with defaults first: visits.csv -> result.json
    
    analyze_visits(input_file="visits.csv", output_file="result_check.json")
    
    try:
        actual_data = []
        with open("result_check.json", "r") as f:
            for line in json.load(f): 
                # Ensure types match exactly. JSON loads numbers as float/int depending on value.
                # Our code explicitly casts rows to int and total to float.
                pass
        
        actual_data = json.load(open("result_check.json"))
    finally:
        if os.path.exists("result_check.json"):
            os.remove("result_check.json")

    original_df = get_original_data()
    
    # Check counts match (number of unique people should be same)
    assert len(actual_data) == len(original_df.drop_duplicates(subset=['family_name', 'given_name', 'country_code'], keep='first')), \
        "Number of aggregated entries does not match number of unique persons in CSV."

    # Verify specific fields for first few rows to ensure mapping is correct and no data loss/type error occurred unexpectedly.
    # We check against the expected calculation derived from pandas groupby directly (which matches analysis.py logic)
    
    actual_sorted = sorted(actual_data, key=lambda x: [x["family_name"], x["given_name"], x["country_code"]])
    expected_list = get_expected_result_from_csv()

    for i in range(len(actual_sorted)):
        act = actual_sorted[i]
        exp = expected_list[i]
        
        assert act['rows'] == exp['rows'], f"Row count mismatch at index {i}: got {act['rows']}, expected {exp['rows']}"
        # Note: float comparison for totals can be tricky, but since input is standard decimal and pandas sum handles it well usually.
        # However, to be safe with floating point issues in test environments (like Python 2 vs 3 or different libs), 
        # we might want a tolerance check if the numbers are large, but here they seem small (<1000).
        assert act['total'] == exp['total'], f"Total amount mismatch at index {i}: got {act['total']}, expected {exp['total']}"

def test_output_format():
    """Test that result.json has the correct structure and types."""
    
    # Re-run analysis to ensure file is fresh for this check if previous tests didn't touch it or cleaned up.
    analyze_visits()
    
    with open("result.json", "r") as f:
        data = json.load(f)

    assert isinstance(data, list), "Output must be a JSON array."
    
    required_keys = {"family_name", "given_name", "country_code", "rows", "total"}
    for entry in data:
        assert set(entry.keys()) == required_keys, f"Keys mismatch: {set(entry.keys())} != {required_keys}"
        
        # Type checks based on analysis.py logic (int cast, float cast)
        assert isinstance(entry['family_name'], str), "family_name should be string."
        assert isinstance(entry['given_name'], str), "given_name should be string."
        assert isinstance(entry['country_code'], str), "country_code should be string."
        assert isinstance(entry['rows'], int), "rows must be integer in JSON output (handled by cast)."
        # 'total' is float. In Python, json.dump converts standard floats to JS numbers. 
        # If the sum was whole number like 372.0 vs 372? The prompt implies keeping precision or casting to float explicitly.
        assert isinstance(entry['total'], (int, float)), "total must be numeric."

def test_no_data_loss():
    """Verify that every unique person in input exists exactly once in output."""
    
    original_df = get_original_data()
    # Get list of tuples for comparison to avoid string formatting issues if CSV reader interprets something weirdly (unlikely with simple data)
    original_tuples = set(zip(original_df['family_name'], original_df['given_name'], original_df['country_code']))

    analyze_visits()
    
    result_data = json.load(open("result.json"))
    # Create a list of tuples from the result JSON to compare sets. 
    # We assume string representation in JSON matches CSV read strings exactly for these simple types.
    result_tuples = set((e['family_name'], e['given_name'], e['country_code']) for e in result_data)

    assert original_tuples == result_tuples, "The set of persons (family/given/country) differs between input and output."
```
