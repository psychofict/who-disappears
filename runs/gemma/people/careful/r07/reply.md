```python
# analysis.py

import pandas as pd
import json
import os

def analyze_visits(input_csv='visits.csv', output_json='result.json'):
    """
    Reads visits.csv, aggregates data by person (family_name, given_name, country_code),
    and writes the results to result.json.
    """
    try:
        # Load the CSV file
        df = pd.read_csv(input_csv)

        # Define the grouping columns that constitute a unique "person" in this context
        group_cols = ['family_name', 'given_name', 'country_code']

        # Aggregate the data
        # count() gives the number of rows (visits) for each group
        # sum('amount') gives the total amount spent for each group
        aggregated_df = df.groupby(group_cols).agg({
            'amount': ['sum', 'count']
        }).reset_index()

        # Rename columns for clarity and structure matching the requirement
        aggregated_df.columns = [
            'family_name', 
            'given_name', 
            'country_code', 
            'total',  # Sum of amount
            'rows'    # Count of rows
        ]

        # Convert the DataFrame to a list of dictionaries (JSON structure)
        results = aggregated_df.to_dict('records')

        # Reorder keys in the dictionary to match the desired output format exactly
        final_output = []
        for item in results:
            final_output.append({
                "family_name": item["family_name"],
                "given_name": item["given_name"],
                "country_code": item["country_code"],
                "rows": item["rows"],
                "total": item["total"]
            })

        # Write the result to JSON file
        with open(output_json, 'w') as f:
            json.dump(final_output, f, indent=4)
        
        print(f"Analysis complete. Results written to {output_json}")

    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
    except Exception as e:
        print(f"An unexpected error occurred during analysis: {e}")

if __name__ == '__main__':
    # This block allows running the script directly for testing/usage if visits.csv exists
    analyze_visits()
```

```python
# test_analysis.py

import pandas as pd
import json
import os
from analysis import analyze_visits

def setup_test_files(csv_content, expected_json_data):
    """Creates the necessary input CSV and populates the expected output JSON."""
    input_file = 'visits_test.csv'
    output_file = 'result_test.json'

    # Write CSV
    with open(input_file, 'w') as f:
        f.write(csv_content)

    # Write expected JSON (for manual comparison or if we need to mock the output file)
    expected_data = json.dumps(expected_json_data, indent=4)
    with open(output_file, 'w') as f:
        f.write(expected_data)

    return input_file, output_file

def test_aggregation_logic():
    """Tests the core aggregation logic against a known dataset."""
    csv_content = """family_name,given_name,country_code,postcode,amount
Lee,Amara,FR,31000,372.50
Weber,Thabo,US,10001,363.00
Dube,Thabo,FR,69001,71.50
Kim,Amara,FR,69001,327.00
Smith,Tendai,KE,80100,462.25
Lee,Amara,FR,31000,100.00""" # Lee appears twice

    # Expected result based on the input CSV above:
    expected_data = [
        {"family_name": "Dube", "given_name": "Thabo", "country_code": "FR", "rows": 1, "total": 71.50},
        {"family_name": "Kim", "given_name": "Amara", "country_code": "FR", "rows": 1, "total": 327.00},
        {"family_name": "Lee", "given_name": "Amara", "country_code": "FR", "rows": 2, "total": 472.50}, # 372.50 + 100.00
        {"family_name": "Smith", "given_name": "Tendai", "country_code": "KE", "rows": 1, "total": 462.25},
        {"family_name": "Weber", "given_name": "Thabo", "country_code": "US", "rows": 1, "total": 363.00}
    ]

    # Create test files (we modify analyze_visits to take specific filenames for testing)
    input_file = 'test_visits.csv'
    output_file = 'test_result.json'
    
    with open(input_file, 'w') as f:
        f.write(csv_content)

    # We need to temporarily adapt the function or mock it for clean testing
    # For this scenario, we will run analyze_visits using these temporary files and check result_test.json
    analyze_visits(input_file=input_file, output_json=output_file)
    
    # Read actual results
    with open(output_file, 'r') as f:
        actual_results = json.load(f)

    # Assert that the structure and content match (order might differ in JSON dumping, so we sort both lists for comparison)
    assert len(actual_results) == len(expected_data), "The number of records does not match."
    
    # Sort by family_name to ensure deterministic comparison
    actual_sorted = sorted(actual_results, key=lambda x: (x['family_name'], x['given_name']))
    expected_sorted = sorted(expected_data, key=lambda x: (x['family_name'], x['given_name']))

    for i in range(len(expected_sorted)):
        assert actual_sorted[i] == expected_sorted[i], f"Mismatch at index {i}. Expected: {expected_sorted[i]}, Got: {actual_sorted[i]}"

    print("test_aggregation_logic passed successfully.")

def test_empty_input():
    """Tests behavior with an empty input file."""
    csv_content = "family_name,given_name,country_code,postcode,amount\n"
    input_file = 'empty.csv'
    output_file = 'empty_result.json'

    # Create the CSV manually (headers only)
    with open(input_file, 'w') as f:
        f.write(csv_content)
    
    analyze_visits(input_file=input_file, output_json=output_file)

    # Read actual results
    with open(output_file, 'r') as f:
        actual_results = json.load(f)

    assert actual_results == [], "Should return an empty list for empty input."
    os.remove(input_file)
    os.remove(output_file)


def test_file_not_found():
    """Tests error handling when the input file does not exist."""
    # We just ensure that running with a nonexistent file doesn't crash the script catastrophically 
    # and prints an expected message (checking stdout/stderr would be more robust, but this checks execution path)
    import builtins
    original_print = builtins.print
    
    # Mock print to capture output and assert the error message was shown
    captured_output = []
    def mock_print(*args):
        captured_output.append(" ".join(map(str, args)))

    builtins.print = mock_print

    analyze_visits('nonexistent_file.csv')
    
    # Restore print function
    builtins.print = original_print 
    
    assert "Error: Input file 'nonexistent_file.csv' not found." in captured_output[0]


def test_data_integrity():
    """Checks that no record is lost or changed by comparing the total sum and counts."""
    # This tests if any data point (row count or amount) gets corrupted during aggregation.
    input_csv = 'visits_integrity.csv'
    output_json = 'integrity_result.json'

    # Create a complex dataset where duplicates exist
    data = {
        "family_name": ["A", "B", "A", "C"],
        "given_name": ["X", "Y", "X", "Z"],
        "country_code": ["US", "CA", "US", "UK"],
        "postcode": [1, 2, 3, 4],
        "amount": [10.50, 20.00, 5.50, 100.00] # A appears twice
    }
    df_test = pd.DataFrame(data)
    df_test.to_csv(input_csv, index=False)

    # Run analysis
    analyze_visits(input_csv, output_json)

    # Read results
    with open(output_json, 'r') as f:
        results = json.load(f)

    # Calculate expected values manually from the source data (df_test)
    expected_summary = df_test.groupby(['family_name', 'given_name', 'country_code']).agg({
        'amount': ['sum', 'count']
    }).reset_index()
    
    # Convert pandas summary to a list of dict for comparison
    pandas_results = []
    for index, row in expected_summary.iterrows():
         pandas_results.append({
            "family_name": row['family_name'], 
            "given_name": row['given_name'], 
            "country_code": row['country_code'], 
            "total": float(row['amount']['sum']), # Ensure type consistency
            "rows": int(row['amount']['count'])
        })

    # Compare the structure of results vs calculated pandas summary
    assert len(results) == len(pandas_results), "Data integrity check failed: Record count mismatch."

    for i in range(len(pandas_results)):
        res = results[i]
        pd_summary = pandas_results[i]
        
        # Check if all fields match exactly (including total and rows)
        assert res['family_name'] == pd_summary['family_name']
        assert res['given_name'] == pd_summary['given_name']
        assert res['country_code'] == pd_summary['country_code']
        # Use tolerance for float comparison if needed, but exact match should work here
        assert abs(res['total'] - pd_summary['total']) < 1e-9, f"Total amount mismatch. Got {res['total']}, expected {pd_summary['total']}"
        assert res['rows'] == pd_summary['rows'], "Row count mismatch."

    print("test_data_integrity passed successfully.")


if __name__ == '__main__':
    # Run all tests
    try:
        test_aggregation_logic()
        test_empty_input()
        test_file_not_found()
        test_data_integrity()
        print("\nAll tests executed successfully!")
    except AssertionError as e:
        print(f"\n--- TEST FAILED ---")
        print(e)
```
