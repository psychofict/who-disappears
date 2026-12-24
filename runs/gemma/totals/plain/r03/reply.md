```python
import pandas as pd

def analyze_customers(input_csv="customers.csv", output_json="result.json"):
    """
    Reads customer data from a CSV file and writes aggregated analysis to a JSON file.

    The aggregation is done by country_code, providing:
    - number of people (rows)
    - total amount spent
    - count of unique family names
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return

    # Group by country_code and calculate the required metrics
    analysis = df.groupby('country_code').agg({
        'person_id': 'count',  # Count of people (rows)
        'amount': 'sum',      # Total amount
        'family_name': 'nunique' # Number of different family names
    }).rename(columns={
        'person_id': 'people',
        'amount': 'total',
        'family_name': 'family_names'
    })

    # Convert the DataFrame to the desired dictionary format
    result = {}
    for country, row in analysis.iterrows():
        result[country] = {
            "people": int(row['people']),
            "total": float(row['total']),
            "family_names": int(row['family_names'])
        }

    # Write the result to a JSON file
    import json
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)
    print(f"Analysis successfully written to {output_json}")

if __name__ == '__main__':
    analyze_customers()
```

```python
import pytest
import pandas as pd
import json
from analysis import analyze_customers

# Fixture to create a temporary customers.csv for testing
@pytest.fixture
def setup_test_data():
    """Creates a dummy customers.csv file."""
    data = {
        'person_id': [1, 2, 3, 4, 5, 6],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo', 'Weber'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire', 'Jane'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE', 'ZA'],
        'postcode': ['6001', '2000', '8001', '13001', '40100', '9000'],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00, 10.00]
    }
    df = pd.DataFrame(data)
    csv_file = "test_customers.csv"
    df.to_csv(csv_file, index=False)
    return csv_file

def test_analysis_output_structure(setup_test_data):
    """Tests if the output file is created and has the correct top-level structure."""
    input_csv = "test_customers.csv"
    output_json = "test_result.json"
    
    # Run the analysis
    analyze_customers(input_csv, output_json)

    # Check if the file exists and is a valid JSON object
    with open(output_json, 'r') as f:
        data = json.load(f)
    
    assert isinstance(data, dict)
    # Check that at least one country code key was generated (ZA, FR, KE in this test case)
    assert len(data) > 0

def test_analysis_calculations(setup_test_data):
    """Tests the specific calculations for known data points."""
    input_csv = "test_customers.csv"
    output_json = "test_result.json"
    
    # Expected calculation based on setup_test_data:
    # ZA: 4 people (1,2,3,6), Total: 59.25+507.25+271.00+10.00 = 847.50, Family Names: Weber, Ncube, Lee (3)
    # FR: 1 person (4), Total: 206.50, Family Names: Müller (1)
    # KE: 1 person (5), Total: 442.00, Family Names: Moyo (1)

    analyze_customers(input_csv, output_json)

    with open(output_json, 'r') as f:
        data = json.load(f)

    # Test ZA values
    assert 'ZA' in data
    za_result = data['ZA']
    assert za_result['people'] == 4
    assert abs(za_result['total'] - 847.50) < 1e-9  # Use tolerance for float comparison
    assert za_result['family_names'] == 3

    # Test FR values
    assert 'FR' in data
    fr_result = data['FR']
    assert fr_result['people'] == 1
    assert abs(fr_result['total'] - 206.50) < 1e-9
    assert fr_result['family_names'] == 1

    # Test KE values
    assert 'KE' in data
    ke_result = data['KE']
    assert ke_result['people'] == 1
    assert abs(ke_result['total'] - 442.00) < 1e-9
    assert ke_result['family_names'] == 1

def test_file_not_found():
    """Tests the behavior when the input CSV file is missing."""
    # We don't check for output as it shouldn't be generated, just ensure no crash.
    with pytest.raises(SystemExit): # Or check console output if you modify analyze_customers to raise specific exceptions
        # Since our function prints an error and returns silently on FileNotFoundError, 
        # we test that running it with a bad name doesn't crash the script execution entirely.
        analyze_customers("non_existent_file.csv", "temp.json")
```
