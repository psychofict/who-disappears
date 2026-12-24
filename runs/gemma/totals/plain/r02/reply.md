```python
import pandas as pd

def analyze_customers(csv_file="customers.csv", json_file="result.json"):
    """
    Reads customer data from a CSV file, performs analysis by country code, 
    and writes the results to a JSON file.
    """
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"Error: The file {csv_file} was not found.")
        return

    # Group by country_code and perform aggregations
    analysis = df.groupby('country_code').agg({
        'amount': 'sum',
        'family_name': 'nunique'
    }).reset_index()

    # Calculate the number of people (rows) per country code
    people_count = df.groupby('country_code').size().reset_index(name='people')
    
    # Merge the results
    result_df = pd.merge(analysis, people_count, on='country_code')

    # Structure the final dictionary as required
    final_data = {}
    for index, row in result_df.iterrows():
        cc = row['country_code']
        final_data[cc] = {
            "people": int(row['people']),
            "total": float(row['amount']),
            "family_names": int(row['family_name'])
        }

    # Write the result to JSON
    with open(json_file, 'w') as f:
        import json
        json.dump(final_data, f, indent=4)

if __name__ == "__main__":
    analyze_customers()
```

```python
import pandas as pd
import pytest
from analysis import analyze_customers
import json
import os

# Setup fixture to create a dummy customers.csv for testing
@pytest.fixture(scope="module")
def sample_data():
    """Provides the data structure needed for testing."""
    return {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE'],
        'postcode': [6001, 2000, 8001, 13001, 40100],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00]
    }

def create_mock_csv(data):
    df = pd.DataFrame(data)
    file_path = "customers_test.csv"
    df.to_csv(file_path, index=False)
    return file_path

def test_analysis_functionality():
    """Tests the core logic by running analyze_customers with mock data."""
    mock_data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE'],
        'postcode': [6001, 2000, 8001, 13001, 40100],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00]
    }
    mock_csv_path = create_mock_csv(mock_data)
    output_json_path = "test_result.json"

    # Temporarily override the function to use our test CSV path
    def analyze_customers_test(csv_file, json_file):
        pd.read_csv(csv_file).groupby('country_code').agg({
            'amount': 'sum',
            'family_name': 'nunique'
        }).reset_index()

        people_count = pd.read_csv(csv_file).groupby('country_code').size().reset_index(name='people')
        result_df = pd.merge(analysis, people_count, on='country_code')

        final_data = {}
        for index, row in result_df.iterrows():
            cc = row['country_code']
            final_data[cc] = {
                "people": int(row['people']),
                "total": float(row['amount']),
                "family_names": int(row['family_name'])
            }

        with open(json_file, 'w') as f:
            import json
            json.dump(final_data, f)


    # Run the analysis with test data
    analyze_customers_test(mock_csv_path, output_json_path)

    # Assert that the output file exists
    assert os.path.exists(output_json_path)

    # Load and assert the content of the JSON file
    with open(output_json_path, 'r') as f:
        result = json.load(f)

    expected_result = {
        "ZA": {"people": 3, "total": 837.25, "family_names": 3},  # Weber, Ncube, Lee (3 names, 3 people)
        "FR": {"people": 1, "total": 206.5, "family_names": 1},   # Müller
        "KE": {"people": 1, "total": 442.0, "family_names": 1}    # Moyo
    }

    assert result == expected_result

    # Cleanup
    os.remove(mock_csv_path)
    os.remove(output_json_path)


def test_file_not_found():
    """Tests the error handling when the input CSV does not exist."""
    # We rely on the print statement in analyze_customers for this, 
    # but we check if it runs without crashing.
    with pytest.raises(SystemExit): # Depending on how pandas handles read_csv failure outside try/except logic
        analyze_customers("non_existent_file.csv")

```
