```python
import pandas as pd
import json
from typing import Dict

def analyze_customers(input_filepath: str = 'customers.csv', output_filepath: str = 'result.json') -> None:
    """
    Reads customer data from a CSV file, performs aggregation by country_code, 
    and writes the results to a JSON file.

    The resulting structure is an object keyed by country_code; each value is:
    {"people": number of rows, "total": sum of amount, "family_names": number of different family names}.

    Args:
        input_filepath: Path to the input customers CSV file.
        output_filepath: Path where the result JSON file will be written.
    """
    try:
        # Read the CSV file into a pandas DataFrame
        df = pd.read_csv(input_filepath)

        if df.empty:
            results = {}
        else:
            # Group by country_code and aggregate the required metrics
            grouped = df.groupby('country_code')
            
            analysis_data = []
            for code, group in grouped:
                people_count = len(group)
                total_amount = group['amount'].sum()
                unique_family_names = group['family_name'].nunique()
                
                analysis_data.append({
                    "country_code": code,
                    "people": people_count,
                    "total": total_amount,
                    "family_names": unique_family_names
                })

            # Convert the list of dictionaries into the required nested structure: 
            # {country_code: {"people": ..., "total": ..., "family_names": ...}}
            results = {item['country_code']: {
                "people": item['people'], 
                "total": item['total'], 
                "family_names": item['family_names']
            } for item in analysis_data}

    except FileNotFoundError:
        print(f"Error: Input file not found at {input_filepath}")
        return
    except Exception as e:
        print(f"An error occurred during processing: {e}")
        return

    # Write the final result to a JSON file
    try:
        with open(output_filepath, 'w') as f:
            json.dump(results, f, indent=4)
        print(f"Successfully analyzed data and wrote results to {output_filepath}")
    except Exception as e:
        print(f"Error writing output file {output_filepath}: {e}")

if __name__ == '__main__':
    # Example usage (assuming customers.csv is present)
    analyze_customers()
```

```python
import pytest
import pandas as pd
import json
from analysis import analyze_customers
import os

@pytest.fixture(scope="module")
def setup_files():
    """Creates necessary input and checks for output files."""
    input_data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE'],
        'postcode': ['6001', '2000', '8001', '13001', '40100'],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00]
    }
    df_input = pd.DataFrame(input_data)
    INPUT_CSV = 'test_customers.csv'
    OUTPUT_JSON = 'test_result.json'

    # Write the test input CSV
    df_input.to_csv(INPUT_CSV, index=False)

    yield INPUT_CSV, OUTPUT_JSON

def cleanup(input_path: str, output_path: str):
    """Removes generated test files."""
    if os.path.exists(input_path):
        os.remove(input_path)
    if os.path.exists(output_path):
        os.remove(output_path)

def test_analysis_correct_aggregation(setup_files):
    """Tests if the aggregation logic produces the correct structure and values."""
    INPUT_CSV, OUTPUT_JSON = setup_files
    
    # Run the analysis function using our specific test filenames
    analyze_customers(input_filepath=INPUT_CSV, output_filepath=OUTPUT_JSON)

    assert os.path.exists(OUTPUT_JSON)

    # Load the result
    with open(OUTPUT_JSON, 'r') as f:
        result = json.load(f)

    # --- Expected Calculations based on provided data ---
    
    # ZA: 3 rows (1, 2, 3). Amounts: 59.25 + 507.25 + 271.00 = 837.50. Names: Weber, Ncube, Lee (3 unique)
    expected_za = {
        "people": 3, "total": 837.50, "family_names": 3
    }
    assert result['ZA'] == expected_za

    # FR: 1 row (4). Amount: 206.50. Names: Müller (1 unique)
    expected_fr = {
        "people": 1, "total": 206.50, "family_names": 1
    }
    assert result['FR'] == expected_fr

    # KE: 1 row (5). Amount: 442.00. Names: Moyo (1 unique)
    expected_ke = {
        "people": 1, "total": 442.00, "family_names": 1
    }
    assert result['KE'] == expected_ke

    # Total records check (must match input count exactly)
    total_people_in_result = sum(data["people"] for data in result.values())
    assert total_people_in_result == 5, "Total people count mismatch."


def test_analysis_empty_input(setup_files):
    """Tests behavior when the input CSV is empty."""
    INPUT_CSV, OUTPUT_JSON = setup_files
    EMPTY_FILE = 'empty_customers.csv'

    # Create an empty file with headers only
    with open(EMPTY_FILE, 'w') as f:
        f.write("person_id,family_name,given_name,country_code,postcode,amount\n")

    analyze_customers(input_filepath=EMPTY_FILE, output_filepath=OUTPUT_JSON)
    
    assert os.path.exists(OUTPUT_JSON)
    with open(OUTPUT_JSON, 'r') as f:
        result = json.load(f)
    
    # Expect an empty dictionary if the input is empty
    assert result == {}

    os.remove(EMPTY_FILE)


def test_analysis_file_not_found():
    """Tests error handling when the input file does not exist."""
    analyze_customers(input_filepath="non_existent_file.csv", output_filepath='temp_out.json')
    # We check if an informative message was printed/handled, though we don't assert stdout here.

```
