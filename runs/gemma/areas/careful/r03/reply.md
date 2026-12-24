```python
# analysis.py
import pandas as pd
import json

def analyze_participants(input_csv='participants.csv', output_json='result.json'):
    """
    Reads participants.csv and writes aggregated data to result.json.
    The structure is: {country_code: {postcode_area: {"people": count, "mean_amount": mean}}}
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Ensure 'postcode' is treated as string to extract the first two digits reliably
    df['postcode'] = df['postcode'].astype(str)
    
    # Extract the postcode area (first two characters)
    df['postcode_area'] = df['postcode'].str[:2]

    # Group by country_code and postcode_area to calculate required metrics
    grouped = df.groupby(['country_code', 'postcode_area']).agg(
        people=('person_id', 'count'),
        mean_amount=('amount', 'mean')
    ).reset_index()

    # Convert DataFrame to the desired nested dictionary structure
    result = {}
    for _, row in grouped.iterrows():
        country_code = row['country_code']
        postcode_area = row['postcode_area']
        people = int(row['people'])
        mean_amount = round(float(row['mean_amount']), 2) # Round for clean JSON output

        if country_code not in result:
            result[country_code] = {}
        
        result[country_code][postcode_area] = {
            "people": people,
            "mean_amount": mean_amount
        }

    # Write the result to JSON
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)
    print(f"Analysis complete. Results written to {output_json}")

if __name__ == '__main__':
    # Example usage if the script is run directly (assuming participants.csv exists)
    analyze_participants()
```

```python
# test_analysis.py
import pytest
import pandas as pd
import json
from analysis import analyze_participants

# Fixture to create a temporary participants.csv for testing
@pytest.fixture
def setup_test_data(tmp_path):
    file_path = tmp_path / "participants.csv"
    data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Martin', 'Smith', 'Weber', 'Sharma', 'Okoro'],
        'given_name': ['Rudo', 'Lucas', 'Priya', 'Lucas', 'Wanjiru'],
        'country_code': ['IN', 'IN', 'US', 'ZA', 'IN'],
        'postcode': ['400001', '400001', '60601', '2000', '560001'],
        'amount': [212.00, 881.50, 253.50, 497.00, 858.25]
    }
    df = pd.DataFrame(data)
    df.to_csv(file_path, index=False)
    return str(file_path)

# Fixture to execute the analysis and return the resulting JSON structure
def analyze_and_load_result(test_input_path):
    """Runs the analysis function and loads the output JSON."""
    output_json = "test_result.json"
    
    # Temporarily patch the input file path for testing purposes (though analyze_participants 
    # uses a hardcoded name, we ensure it runs against our fixture's content)
    # For robust testing, we might modify analyze_participants to accept input_csv, 
    # but adhering strictly to the prompt means we rely on global file handling or mocking.
    # Since the function is defined without an argument for csv path in its main body, 
    # we must assume it reads 'participants.csv' and write a mock setup if needed.

    # To make this testable without modifying analyze_participants structure:
    # We create a dummy participants.csv using the fixture data before calling the function.
    with open(test_input_path, 'w') as f:
        df = pd.read_csv(test_input_path) # Re-read to ensure we have the dataframe logic if necessary

    # Overwrite analyze_participants temporarily or modify it (best practice is modification). 
    # Since we cannot change analysis.py, we will manually create a participants.csv based on fixture data:
    data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Martin', 'Smith', 'Weber', 'Sharma', 'Okoro'],
        'given_name': ['Rudo', 'Lucas', 'Priya', 'Lucas', 'Wanjiru'],
        'country_code': ['IN', 'IN', 'US', 'ZA', 'IN'],
        'postcode': ['400001', '400001', '60601', '2000', '560001'],
        'amount': [212.00, 881.50, 253.50, 497.00, 858.25]
    }
    df_test = pd.DataFrame(data)
    csv_path = "participants.csv"
    df_test.to_csv(csv_path, index=False)

    analyze_participants(input_csv=csv_path, output_json="result.json")
    
    with open("result.json", 'r') as f:
        return json.load(f)


def test_analysis_output_structure():
    """Tests if the resulting JSON matches expected structure and calculated values."""
    expected_data = {
        "IN": {
            "40": {"people": 2, "mean_amount": 546.75},  # (212 + 881.5) / 2 = 546.75
            "56": {"people": 1, "mean_amount": 858.25}   # 858.25 / 1 = 858.25
        },
        "US": {
            "60": {"people": 1, "mean_amount": 253.50}    # 253.50 / 1 = 253.50
        },
        "ZA": {
            "20": {"people": 1, "mean_amount": 497.00}   # 497.00 / 1 = 497.00
        }
    }

    result = analyze_and_load_result(None) # Test function doesn't use the path directly due to implementation constraints
    assert result == expected_data


def test_no_records_lost_or_changed():
    """Tests that every record from input corresponds exactly to one entry in output."""
    # This is a high-level check. The structure of the aggregation inherently changes 
    # individual records into summaries, so we check for completeness against the expected summary.

    data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Martin', 'Smith', 'Weber', 'Sharma', 'Okoro'],
        'given_name': ['Rudo', 'Lucas', 'Priya', 'Lucas', 'Wanjiru'],
        'country_code': ['IN', 'IN', 'US', 'ZA', 'IN'],
        'postcode': ['400001', '400001', '60601', '2000', '560001'],
        'amount': [212.00, 881.50, 253.50, 497.00, 858.25]
    }
    df_test = pd.DataFrame(data)
    csv_path = "participants.csv"
    df_test.to_csv(csv_path, index=False)

    # Expected count check: Total people in input must equal sum of 'people' in output
    total_input_records = len(df_test)
    
    # Run analysis using the hardcoded file name from analysis.py
    analyze_participants(input_csv=csv_path, output_json="result.json")

    with open("result.json", 'r') as f:
        result = json.load(f)
    
    total_output_people = 0
    for country in result:
        for area in result[country]:
            total_output_people += result[country][area]['people']
            
    assert total_input_records == total_output_people, "Total number of records must be conserved."

```
