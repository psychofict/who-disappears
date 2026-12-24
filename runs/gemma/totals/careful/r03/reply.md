```python
import pandas as pd
import json

def analyze_customers(input_csv="customers.csv", output_json="result.json"):
    """
    Reads customer data from a CSV file and generates an aggregated JSON report 
    by country code.

    The resulting JSON is keyed by country_code, and each value contains:
    - "people": number of rows (customers) in that country.
    - "total": sum of the 'amount' for that country.
    - "family_names": number of unique family names in that country.

    Args:
        input_csv (str): Path to the input CSV file.
        output_json (str): Path where the resulting JSON should be written.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by country_code and aggregate the required metrics
    analysis = df.groupby('country_code').agg(
        people=('person_id', 'count'),  # Count of records per group
        total=('amount', 'sum'),       # Sum of amounts per group
        family_names=('family_name', 'nunique') # Count of unique family names per group
    )

    # Convert the DataFrame to a dictionary where keys are country codes (index)
    result = analysis.to_dict('index')

    # Write the result to the specified JSON file
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)
    
    print(f"Analysis complete. Results written to {output_json}")

if __name__ == "__main__":
    # Example usage if the script is run directly (for local testing setup)
    analyze_customers()
```

```python
import pytest
import pandas as pd
import json
from analysis import analyze_customers # Assuming analysis.py is in the same directory
import os

def create_mock_csv(filepath, data):
    """Helper function to create a mock customers.csv file."""
    df = pd.DataFrame(data)
    df.to_csv(filepath, index=False)

@pytest.fixture(scope="function")
def setup_files():
    INPUT_FILE = "customers_test.csv"
    OUTPUT_FILE = "result_test.json"
    
    # Test Case 1: Provided example data (ZA, FR, KE)
    mock_data_example = [
        (1, 'Weber', 'Priya', 'ZA', '6001', 59.25),
        (2, 'Ncube', 'John', 'ZA', '2000', 507.25),
        (3, 'Lee', 'Rudo', 'ZA', '8001', 271.00),
        (4, 'Müller', 'Rudo', 'FR', '13001', 206.50),
        (5, 'Moyo', 'Claire', 'KE', '40100', 442.00)
    ]

    create_mock_csv(INPUT_FILE, mock_data_example)
    yield INPUT_FILE, OUTPUT_FILE

    # Cleanup after the test runs
    if os.path.exists(INPUT_FILE):
        os.remove(INPUT_FILE)
    if os.path.exists(OUTPUT_FILE):
        os.remove(OUTPUT_FILE)


def test_analysis_correctly_processes_data(setup_files):
    """Tests if the analysis function produces the correct output structure and values."""
    INPUT_FILE, OUTPUT_FILE = setup_files
    
    # Run the analysis using the mocked input file name for testing purposes
    analyze_customers(input_csv=INPUT_FILE, output_json=OUTPUT_FILE)

    assert os.path.exists(OUTPUT_FILE)
    
    with open(OUTPUT_FILE, 'r') as f:
        result = json.load(f)

    # --- Expected Results Verification ---
    
    # ZA Calculations: 3 people (1, 2, 3), Total Amount: 59.25 + 507.25 + 271.00 = 837.50, Unique Names: Weber, Ncube, Lee (3)
    za_expected = {"people": 3, "total": 837.50, "family_names": 3}
    assert result['ZA'] == za_expected

    # FR Calculations: 1 person (4), Total Amount: 206.50, Unique Names: Müller (1)
    fr_expected = {"people": 1, "total": 206.50, "family_names": 1}
    assert result['FR'] == fr_expected

    # KE Calculations: 1 person (5), Total Amount: 442.00, Unique Names: Moyo (1)
    ke_expected = {"people": 1, "total": 442.00, "family_names": 1}
    assert result['KE'] == ke_expected

    # Check total number of countries processed
    assert len(result) == 3


def test_analysis_handles_empty_file():
    """Tests behavior when the input CSV is empty."""
    INPUT_FILE = "customers_empty.csv"
    OUTPUT_FILE = "result_empty.json"
    create_mock_csv(INPUT_FILE, []) # Create an empty DF (0 rows)

    analyze_customers(input_csv=INPUT_FILE, output_json=OUTPUT_FILE)

    assert os.path.exists(OUTPUT_FILE)
    with open(OUTPUT_FILE, 'r') as f:
        result = json.load(f)
    
    # An empty input should result in an empty dictionary/object
    assert result == {}

    if os.path.exists(INPUT_FILE):
        os.remove(INPUT_FILE)
    if os.path.exists(OUTPUT_FILE):
        os.remove(OUTPUT_FILE)


def test_analysis_handles_missing_file():
    """Tests that the script gracefully handles a missing input file."""
    # We use a name guaranteed not to exist
    with patch('builtins', mock=True), patch('pandas.read_csv') as mock_pd_read:
        mock_pd_read.side_effect = FileNotFoundError
        
        # Capture stdout/stderr to verify the error message printed
        from io import StringIO
        import sys
        captured_output = StringIO()
        sys.stdout = captured_output

        analyze_customers(input_csv="non_existent_file.csv", output_json="dummy.json")
        
        sys.stdout = sys.__stdout # Restore stdout
        assert "Error: Input file 'non_existent_file.csv' not found." in captured_output.getvalue()

```
