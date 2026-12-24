```python
import pandas as pd
import json

def analyze_customers(csv_file="customers.csv", json_file="result.json"):
    """
    Reads customer data from a CSV file, performs aggregation by country_code, 
    and writes the results to a JSON file.
    """
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"Error: {csv_file} not found.")
        return

    # Group by country_code and calculate required metrics
    analysis = df.groupby('country_code').agg({
        'amount': 'sum',
        'family_name': 'nunique'  # Count unique family names
    }).reset_index()

    # Calculate the number of people (rows) per country code
    people_count = df['country_code'].value_counts().to_dict()

    # Prepare the final structure
    result = {}
    for _, row in analysis.iterrows():
        country_code = row['country_code']
        total_amount = row['amount']
        unique_family_names = row['family_name']
        num_people = people_count[country_code]

        result[country_code] = {
            "people": num_people,
            "total": round(float(total_amount), 2),  # Round total amount for consistency
            "family_names": int(unique_family_names)
        }

    # Write the result to a JSON file
    with open(json_file, 'w') as f:
        json.dump(result, f, indent=4)
    
    print(f"Analysis complete. Results written to {json_file}")

if __name__ == "__main__":
    # Assuming customers.csv is in the same directory when running directly
    analyze_customers()
```

```python
import pytest
import pandas as pd
import json
from unittest.mock import patch, mock_open
from analysis import analyze_customers

@pytest.fixture
def sample_data():
    """Provides sample customer data for testing."""
    return {
        'person_id': [1, 2, 3, 4, 5, 6],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Muller', 'Moyo', 'Weber'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire', 'Jane'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE', 'ZA'],
        'postcode': ['6001', '2000', '8001', '13001', '40100', '5000'],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00, 10.00]
    }

@pytest.fixture
def customers_csv(tmp_path, sample_data):
    """Creates a temporary customers.csv file."""
    df = pd.DataFrame(sample_data)
    csv_file = tmp_path / "customers.csv"
    df.to_csv(csv_file, index=False)
    return str(csv_file)

def test_analysis_success(customers_csv, tmp_path):
    """Tests if analyze_customers runs correctly and produces the expected JSON structure."""
    result_json = tmp_path / "result.json"
    
    # Run the function under test
    analyze_customers(csv_file=customers_csv, json_file=str(result_json))

    assert result_json.exists()
    
    # Load and check content
    with open(result_json, 'r') as f:
        data = json.load(f)

    # Expected structure based on sample data:
    # ZA: 4 people (1, 2, 3, 6), Total: 59.25+507.25+271.00+10.00 = 847.50, Unique Families: Weber, Ncube, Lee (3)
    # FR: 1 person (4), Total: 206.50, Unique Families: Müller (1)
    # KE: 1 person (5), Total: 442.00, Unique Families: Moyo (1)

    assert "ZA" in data
    assert "FR" in data
    assert "KE" in data

    # Check ZA details
    za_data = data["ZA"]
    assert za_data["people"] == 4
    assert za_data["total"] == 847.50
    assert za_data["family_names"] == 3 # Weber, Ncube, Lee

    # Check FR details
    fr_data = data["FR"]
    assert fr_data["people"] == 1
    assert fr_data["total"] == 206.50
    assert fr_data["family_names"] == 1 # Müller

def test_analysis_file_not_found(tmp_path, capsys):
    """Tests behavior when the input CSV file does not exist."""
    non_existent_file = tmp_path / "missing.csv"
    with patch('builtins.open', side_effect=FileNotFoundError), \
         patch('analysis.pd.read_csv', side_effect=FileNotFoundError):
        analyze_customers(csv_file=str(non_existent_file))
        # Check if the error message was printed to stdout/stderr (depending on implementation)
        captured = capsys.readouterr()
        assert "Error: missing.csv not found." in captured.out

def test_analysis_empty_csv(tmp_path, tmp_path):
    """Tests behavior when the input CSV is empty."""
    df_empty = pd.DataFrame({
        'person_id': [], 'family_name': [], 'given_name': [], 
        'country_code': [], 'postcode': [], 'amount': []
    })
    csv_file = tmp_path / "empty.csv"
    df_empty.to_csv(csv_file, index=False)
    result_json = tmp_path / "result.json"

    # Run the function under test (it should create an empty JSON object {})
    analyze_customers(csv_file=str(csv_file), json_file=str(result_json))

    with open(result_json, 'r') as f:
        data = json.load(f)
    
    assert data == {}

```
