```python
import pandas as pd
import json

def analyze_visits(input_csv="visits.csv", output_json="result.json"):
    """
    Reads visit data from a CSV, aggregates visits per person (family_name, given_name, country_code),
    and writes the summary to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by the unique identifiers for a person and aggregate
    analysis_df = df.groupby(['family_name', 'given_name', 'country_code']).agg({
        'amount': ['count', 'sum']
    }).reset_index()

    # Rename columns to match the required output structure
    analysis_df.columns = [
        'family_name', 
        'given_name', 
        'country_code', 
        'rows', 
        'total'
    ]

    # Convert 'total' from numpy type to standard Python float/int if necessary for JSON serialization
    analysis_df['total'] = analysis_df['total'].astype(float)


    # Convert DataFrame rows to the required list of dictionaries format
    result_list = analysis_df.to_dict('records')

    # Write the result to a JSON file
    with open(output_json, 'w') as f:
        json.dump(result_list, f, indent=4)
    
    print(f"Analysis complete. Results written to {output_json}")

if __name__ == '__main__':
    # Example usage (requires visits.csv to exist)
    analyze_visits()
```

```python
import pytest
import pandas as pd
import json
from analysis import analyze_visits
import os

@pytest.fixture(autouse=True)
def setup_and_teardown():
    """Fixture to create a temporary CSV and clean up after tests."""
    test_data = {
        'family_name': ['Lee', 'Weber', 'Dube', 'Kim', 'Smith', 'Lee'],
        'given_name': ['Amara', 'Thabo', 'Thabo', 'Amara', 'Tendai', 'Amara'],
        'country_code': ['FR', 'US', 'FR', 'FR', 'KE', 'FR'],
        'postcode': ['31000', '10001', '69001', '69001', '80100', '31001'],
        'amount': [372.50, 363.00, 71.50, 327.00, 462.25, 100.00]
    }
    test_df = pd.DataFrame(test_data)
    input_csv = "test_visits.csv"
    output_json = "test_result.json"

    # Setup: Create the test CSV
    test_df.to_csv(input_csv, index=False)
    yield 

    # Teardown: Clean up files
    if os.path.exists(input_csv):
        os.remove(input_csv)
    if os.path.exists(output_json):
        os.remove(output_json)


def test_analysis_structure_and_content():
    """Tests if the output JSON contains the correct structure and aggregated data."""
    
    # We need a modified version of analyze_visits to accept specific filenames for testing
    from analysis import analyze_visits as analyze_visits_test

    analyze_visits_test("test_visits.csv", "test_result.json")
    
    assert os.path.exists("test_result.json")
    
    with open("test_result.json", 'r') as f:
        result = json.load(f)

    # Check if the output is a list and not empty
    assert isinstance(result, list)
    assert len(result) > 0

    # Check specific expected aggregations based on test_data:
    # Lee, Amara, FR: Rows=2 (372.50 + 100.00), Total=472.50
    lee_amara_fr = next((item for item in result if item['family_name'] == 'Lee' and item['given_name'] == 'Amara' and item['country_code'] == 'FR'), None)
    assert lee_amara_fr is not None
    assert lee_amara_fr['rows'] == 2
    # Use pytest.approx for float comparisons
    assert lee_amara_fr['total'] == pytest.approx(472.50)

    # Kim, Amara, FR: Rows=1, Total=327.00
    kim_amara_fr = next((item for item in result if item['family_name'] == 'Kim' and item['given_name'] == 'Amara' and item['country_code'] == 'FR'), None)
    assert kim_amara_fr is not None
    assert kim_amara_fr['rows'] == 1
    assert kim_amara_fr['total'] == pytest.approx(327.00)

    # Weber, Thabo, US: Rows=1, Total=363.00
    weber_thabo_us = next((item for item in result if item['family_name'] == 'Weber' and item['given_name'] == 'Thabo' and item['country_code'] == 'US'), None)
    assert weber_thabo_us is not None
    assert weber_thabo_us['rows'] == 1
    assert weber_thabo_us['total'] == pytest.approx(363.00)


def test_non_existent_file():
    """Tests behavior when the input CSV file does not exist."""
    # We use a mock or just rely on checking if an error message is printed/handled, 
    # as we cannot easily assert stdout without capturing it in this setup.
    # The function should execute without crashing and print an error message.
    from analysis import analyze_visits
    with pytest.raises(SystemExit): # Expecting system exit or clear failure based on implementation
        analyze_visits("non_existent.csv", "should_not_write.json")

```
