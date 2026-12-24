```python
# analysis.py
import pandas as pd
import json

def analyze_visits(input_csv="visits.csv", output_json="result.json"):
    """
    Reads visits from a CSV file, aggregates the data by person (family_name, given_name, country_code),
    and writes the summary to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by person and aggregate
    grouped = df.groupby(['family_name', 'given_name', 'country_code']).agg(
        rows=('amount', 'count'),
        total=('amount', 'sum')
    ).reset_index()

    # Convert DataFrame to the required list of dictionaries format
    result_list = grouped.to_dict('records')

    # Format output to match the specific structure requested (though pandas handles most of it)
    formatted_output = []
    for record in result_list:
        formatted_output.append({
            "family_name": record['family_name'],
            "given_name": record['given_name'],
            "country_code": record['country_code'],
            "rows": int(record['rows']),  # Ensure rows is an integer
            "total": float(record['total']) # Ensure total is a float
        })

    # Write the result to JSON
    with open(output_json, 'w') as f:
        json.dump(formatted_output, f, indent=4)
    print(f"Analysis complete. Results written to {output_json}")

if __name__ == "__main__":
    # This block allows the script to be run directly for testing/usage if visits.csv exists
    analyze_visits()
```

```python
# test_analysis.py
import pytest
import pandas as pd
import os
from analysis import analyze_visits

@pytest.fixture(autouse=True)
def setup():
    """Fixture to set up a temporary input CSV before each test."""
    csv_content = """family_name,given_name,country_code,postcode,amount
Lee,Amara,FR,31000,372.50
Weber,Thabo,US,10001,363.00
Dube,Thabo,FR,69001,71.50
Kim,Amara,FR,69001,327.00
Smith,Tendai,KE,80100,462.25
Lee,Amara,FR,99999,100.00
Weber,Thabo,US,20000,50.00"""
    with open("visits.csv", "w") as f:
        f.write(csv_content)

def teardown():
    """Fixture to clean up the temporary files after each test."""
    if os.path.exists("visits.csv"):
        os.remove("visits.csv")
    # Check if result.json was created, and remove it if it exists
    if os.path.exists("result.json"):
        os.remove("result.json")

def test_analysis_output(setup):
    """Tests that the analysis function produces the correct aggregated results."""
    analyze_visits()

    assert os.path.exists("result.json")
    with open("result.json", "r") as f:
        data = json.load(f)

    # Expected structure and values based on setup data:
    # Lee, Amara, FR: Rows=2 (372.50 + 100.00), Total=472.50
    # Weber, Thabo, US: Rows=2 (363.00 + 50.00), Total=413.00
    # Dube, Thabo, FR: Rows=1, Total=71.50
    # Kim, Amara, FR: Rows=1, Total=327.00
    # Smith, Tendai, KE: Rows=1, Total=462.25

    expected_data = [
        {"family_name": "Lee", "given_name": "Amara", "country_code": "FR", "rows": 2, "total": 472.5},
        {"family_name": "Weber", "given_name": "Thabo", "country_code": "US", "rows": 2, "total": 413.0},
        {"family_name": "Dube", "given_name": "Thabo", "country_code": "FR", "rows": 1, "total": 71.5},
        {"family_name": "Kim", "given_name": "Amara", "country_code": "FR", "rows": 1, "total": 327.0},
        {"family_name": "Smith", "given_name": "Tendai", "country_code": "KE", "rows": 1, "total": 462.25}
    ]

    # Sort both lists of results to ensure comparison is order-independent
    def sort_key(item):
        return (item['family_name'], item['given_name'], item['country_code'])

    assert sorted(data, key=sort_key) == sorted(expected_data, key=sort_key)

```
