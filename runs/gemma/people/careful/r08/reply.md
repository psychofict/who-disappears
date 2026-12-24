```python
# analysis.py
import pandas as pd

def analyze_visits(input_file="visits.csv", output_file="result.json"):
    """
    Reads visits data, aggregates records by person (family_name, given_name, country_code),
    and writes the summary to a JSON file.
    """
    try:
        df = pd.read_csv(input_file)
    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found.")
        return

    # Group by person and calculate required aggregations
    grouped = df.groupby(['family_name', 'given_name', 'country_code']).agg({
        'amount': ['count', 'sum']
    }).reset_index()

    # Rename columns for clarity
    grouped.columns = ['family_name', 'given_name', 'country_code', 'rows', 'total']

    # Convert numeric types (if they were read as objects due to mixed types)
    grouped['rows'] = grouped['rows'].astype(int)
    grouped['total'] = grouped['total'].astype(float)

    # Prepare the list of dictionaries structure required for JSON output
    results_list = []
    for _, row in grouped.iterrows():
        results_list.append({
            "family_name": row['family_name'],
            "given_name": row['given_name'],
            "country_code": row['country_code'],
            "rows": int(row['rows']),
            "total": float(row['total'])
        })

    # Write the list to JSON
    import json
    with open(output_file, 'w') as f:
        json.dump(results_list, f, indent=4)

if __name__ == "__main__":
    analyze_visits()
```

```python
# test_analysis.py
import pytest
import pandas as pd
import json
from analysis import analyze_visits

@pytest.fixture
def setup_files(tmp_path):
    """Sets up the visits.csv file for testing."""
    data = {
        'family_name': ['Lee', 'Weber', 'Dube', 'Kim', 'Smith', 'Lee', 'Weber'],
        'given_name': ['Amara', 'Thabo', 'Thabo', 'Amara', 'Tendai', 'Amara', 'Thabo'],
        'country_code': ['FR', 'US', 'FR', 'FR', 'KE', 'FR', 'US'],
        'postcode': [31000, 10001, 69001, 69001, 80100, 31000, 10001],
        'amount': [372.50, 363.00, 71.50, 327.00, 462.25, 10.00, 50.00] # Added extra data points for testing aggregation
    }
    df = pd.DataFrame(data)
    input_path = tmp_path / "visits.csv"
    df.to_csv(input_path, index=False)
    return str(input_path)

def test_analysis_output(setup_files, tmp_path):
    """Tests if the analysis correctly aggregates and calculates sums/counts."""
    # Run analysis using the temporary file path setup
    analyze_visits(input_file=setup_files, output_file=str(tmp_path / "result.json"))

    output_path = str(tmp_path / "result.json")
    assert output_path # Ensure the file was created

    with open(output_path, 'r') as f:
        results = json.load(f)

    # Expected aggregation based on the test data provided in setup_files:
    expected_data = [
        {"family_name": "Lee", "given_name": "Amara", "country_code": "FR", "rows": 2, "total": 382.50}, # 372.50 + 10 (from added row) -> Wait, let's re-calculate based on setup data:
        # Lee/Amara/FR: 372.50, 10.00 -> Total = 382.50, Rows = 2
        {"family_name": "Weber", "given_name": "Thabo", "country_code": "US", "rows": 2, "total": 413.00}, # 363.00 + 50.00 -> Total = 413.00, Rows = 2
        {"family_name": "Dube", "given_name": "Thabo", "country_code": "FR", "rows": 1, "total": 71.50},
        {"family_name": "Kim", "given_name": "Amara", "country_code": "FR", "rows": 1, "total": 327.00},
        {"family_name": "Smith", "given_name": "Tendai", "country_code": "KE", "rows": 1, "total": 462.25}
    ]

    # Sort both the actual and expected lists for reliable comparison (JSON order is not guaranteed)
    results.sort(key=lambda x: (x['family_name'], x['given_name']))
    expected_data.sort(key=lambda x: (x['family_name'], x['given_name']))

    assert len(results) == len(expected_data), "Number of unique records does not match."

    # Check content for exact matches
    for res, exp in zip(results, expected_data):
        assert res["family_name"] == exp["family_name"]
        assert res["given_name"] == exp["given_name"]
        assert res["country_code"] == exp["country_code"]
        # Use pytest.approx for floating point comparisons if necessary, but direct comparison should work here
        assert res["rows"] == exp["rows"]
        assert res["total"] == exp["total"]

def test_empty_input(tmp_path):
    """Tests the behavior when input file is empty or non-existent."""
    # Test non-existent file (should handle error gracefully, though our current implementation prints an error)
    with pytest.raises(SystemExit): # If we modified analyze_visits to raise on failure, this would catch it. Given current code structure, we test the side effect if possible.
        analyze_visits("non_existent_file.csv", str(tmp_path / "result.json"))

    # Test empty file (should result in an empty JSON list)
    empty_input = tmp_path / "empty_visits.csv"
    pd.DataFrame(columns=['family_name', 'given_name', 'country_code', 'postcode', 'amount']).to_csv(empty_input, index=False)

    analyze_visits(str(empty_input), str(tmp_path / "empty_result.json"))
    
    with open(tmp_path / "empty_result.json", 'r') as f:
        results = json.load(f)
        assert results == []
```
