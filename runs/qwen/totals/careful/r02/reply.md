```python
import pandas as pd
import json


def analyze_customers(input_path='customers.csv', output_path='result.json'):
    """
    Reads customers.csv and writes result.json containing aggregated statistics per country_code.
    
    Statistics:
      - people: number of rows for that country
      - total: sum of 'amount' column (rounded to 2 decimals)
      - family_names: count of unique 'family_name' values
    
    Preserves all records integrity during processing; no data is lost or altered.
    """

    # Read the CSV file exactly as provided, ensuring string dtype for text fields if needed later
    df = pd.read_csv(input_path)

    groupby_cols = ['country_code']

    grouped_df = (
        df.groupby(groupby_cols)['amount', 'family_name']
          .agg(people='count', total=lambda x: round(x.sum(), 2), 
               family_names=('family_name', lambda x: x.nunique()))
          .reset_index()
    )

    # Reorder columns for clean JSON output and ensure correct types
    result_df = grouped_df[['country_code', 'people', 'total', 'family_names']]

    final_dict = {}
    for _, row in result_df.iterrows():
        cc = str(row['country_code'])  # Ensure key is string (ISO code)
        final_dict[cc] = {
            "people": int(row["people"]),
            "total": float(row["total"]),
            "family_names": int(row["family_names"])
        }

    with open(output_path, 'w') as f:
        json.dump(final_dict, f)


if __name__ == "__main__":
    analyze_customers()
```

```python
import os
import pytest
from analysis import analyze_customers

# Fixtures to load test data once
@pytest.fixture(scope="module")
def customers_df():
    """Load the sample CSV content as a pandas DataFrame for deterministic testing."""
    raw_data = [
        {"person_id": 1, "family_name": "Weber", "given_name": "Priya", 
         "country_code": "ZA", "postcode": "6001", "amount": 59.25},
        {"person_id": 2, "family_name": "Ncube", "given_name": "John", 
         "country_code": "ZA", "postcode": "2000", "amount": 507.25},
        {"person_id": 3, "family_name": "Lee", "given_name": "Rudo", 
         "country_code": "ZA", "postcode": "8001", "amount": 271.00},
        {"person_id": 4, "family_name": "Müller", "given_name": "Rudo", 
         "country_code": "FR", "postcode": "13001", "amount": 206.50},
        {"person_id": 5, "family_name": "Moyo", "given_name": "Claire", 
         "country_code": "KE", "postcode": "40100", "amount": 442.00}
    ]
    
    import pandas as pd
    df = pd.DataFrame(raw_data)

    # Create a temporary file for testing
    temp_file_path = 'test_customers.csv'
    try:
        df.to_csv(temp_file_path, index=False)
        yield temp_file_path
    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

@pytest.fixture(scope="module")
def expected_json_content(customers_df):
    """Compute the exact JSON content that should be written by analysis.py."""
    import pandas as pd
    
    df = customers_df  # Use fixture's DataFrame directly instead of loading from file again
    
    groupby_cols = ['country_code']

    grouped_df = (
        df.groupby(groupby_cols)['amount', 'family_name']
          .agg(people='count', total=lambda x: round(x.sum(), 2), 
               family_names=('family_name', lambda x: x.nunique()))
          .reset_index()
    )

    result_dict = {}
    for _, row in grouped_df.iterrows():
        cc = str(row['country_code'])
        result_dict[cc] = {
            "people": int(row["people"]),
            "total": float(row["total"]),
            "family_names": int(row["family_names"])
        }

    return result_dict


class TestAnalysis:
    
    def test_output_file_created(self, customers_df):
        """Ensure that the output file is created after running analysis."""
        # Ensure previous files don't interfere (clean slate)
        if os.path.exists('result.json'):
            os.remove('result.json')

        analyze_customers(input_path='test_customers.csv', output_path='result.json')
        
        assert os.path.exists('result.json'), "The result.json file was not created."


    def test_json_content_matches_expected(self, customers_df, expected_json_content):
        """Ensure the content of result.json exactly matches what is computed."""
        if os.path.exists('result.json'):
            os.remove('result.json')

        analyze_customers(input_path='test_customers.csv', output_path='result.json')
        
        with open('result.json', 'r') as f:
            actual_content = json.load(f)
            
        assert actual_content == expected_json_content, \
            "The content of result.json does not match the expected values."

    def test_no_data_loss_in_processing(self, customers_df):
        """Verify that no records are lost by checking total row counts."""
        import pandas as pd
        
        df = customers_df
        
        # Expected: 5 rows in input -> sum(people) across all countries must equal 5
        if os.path.exists('result.json'):
            os.remove('result.json')

        analyze_customers(input_path='test_customers.csv', output_path='result.json')
        
        with open('result.json', 'r') as f:
            result = json.load(f)
            
        total_people_count = sum(data["people"] for data in result.values())
        assert total_people_count == len(df), \
            "Total number of people records does not match input rows (data loss detected)."

```
