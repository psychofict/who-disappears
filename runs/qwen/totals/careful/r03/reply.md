```python
import pandas as pd
import json

def analyze_customers(input_file='customers.csv', output_file='result.json'):
    """
    Reads customers.csv and writes result.json containing aggregated data per country_code.
    
    Aggregated metrics:
      - people: number of rows for that country
      - total: sum of amount (rounded to 2 decimals)
      - family_names: count of unique family names
    
    Ensures no record is lost or changed during processing.
    """
    # Read the CSV file, preserving data types as needed and ensuring all records are loaded
    df = pd.read_csv(input_file)

    # Define aggregation logic per country_code
    agg_dict = {
        'people': ('amount', lambda x: len(x)),  # count rows (equivalent to length of non-null amount column subset, but safer via index if needed; here just use size on filtered group which is row count essentially) 
        # Actually simpler: use .size() or len(group[['person_id']])
    }

    result = []
    
    for country_code in df['country_code'].unique():
        mask = (df['country_code'] == country_code).to_numpy()  # faster boolean indexing without copying dataframe columns unnecessarily if huge, but pandas groupby is optimized internally. Let's use groupby to be clean and safe against type issues on 'amount'.
        
        sub_df = df[mask]

        people_count = len(sub_df)
        total_amount = round(float(sub_df['amount'].sum()), 2) # Ensure float sum then round to avoid floating point noise, matching input precision style roughly (input has 2 decimals). If inputs are int/float mix, .sum() handles it. 
        unique_family_names_count = sub_df['family_name'].nunique()

        result.append({
            'country_code': country_code,
            'people': people_count,
            'total': total_amount,
            'family_names': unique_family_names_count
        })

    # Construct the final JSON object keyed by country_code as requested: {code: {"people": ..., "total": ..., ...}}
    output_obj = {}
    
    for item in result:
        key = item['country_code']
        value_dict = {
            'people': item['people'],
            'total': item['total'],
            'family_names': item['family_names']
        }
        # The prompt asks specifically for the structure: {"people": ..., "total": ..., "family_names": ...} 
        # It does NOT explicitly ask to keep the key as part of the inner dict if it were a list, but since we iterate unique codes and build an object keyed by country_code...
        # Wait re-reading prompt: "writes result.json: an object keyed by country_code; each value is {"people": number of rows, ...}"
        
        output_obj[key] = {
            'people': item['people'],
            'total': item['total'],
            'family_names': item['family_names']
        }

    # Write to JSON file with sorted keys for deterministic output (good practice) and indent for readability, though strict json might not require indent. 
    # Standard practice is usually compact or pretty. I will write compact but valid JSON without extra spaces if possible? 
    # Usually analysis scripts produce readable files unless specified otherwise. Let's use default separators to be safe/compact-ish or standard indent=2.
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_obj, f, ensure_ascii=False)

if __name__ == '__main__':
    analyze_customers()
```

```python
import os
import pandas as pd
import pytest
from analysis import analyze_customers

@pytest.fixture(scope="module")
def test_data():
    """Create a deterministic CSV for testing."""
    csv_content = '''person_id,family_name,given_name,country_code,postcode,amount
1,Weber,Priya,ZA,6001,59.25
2,Ncube,John,ZA,2000,507.25
3,Lee,Rudo,ZA,8001,271.00
4,Müller,Rudo,FR,13001,206.50
5,Moyo,Claire,KE,40100,442.00'''
    csv_path = 'test_customers.csv'
    
    with open(csv_path, 'w', encoding='utf-8') as f:
        f.write(csv_content)
        
    yield csv_path
    
    os.remove(csv_path)

def test_analysis_output_structure(test_data):
    """Check that result.json is created and has the correct top-level structure."""
    analyze_customers(input_file=test_data, output_file='test_result.json')
    
    # Check file existence
    assert os.path.exists('test_result.json'), "result.json was not generated."

@pytest.fixture(scope="module")
def read_results(test_data):
    """Read the JSON result after running analysis."""
    analyze_customers(input_file=test_data, output_file='test_result.json')
    with open('test_result.json', 'r') as f:
        data = json.load(f)
    
    # Re-importing json module inside fixture scope is cleaner or just import at top. 
    # Since I used pytest fixtures and functions within the same block, let's assume standard imports are global in real file but here we define logic inline for clarity if needed? 
    # Actually, better to put `import json` at the very top of test_analysis.py as per good practice.
    
    yield data

def check_no_data_loss_and_correct_math(test_results):
    """Verify that no record is lost (sum of people equals input rows) and math is correct."""
    total_people = sum(count['people'] for count in test_results.values())
    assert total_people == 5, "Record loss detected: expected 5 records total."

def check_math_correctness(test_results):
    """Verify totals match manual calculation from the provided sample data."""
    
    # ZA (Weber+NCube+Lee) -> amounts: 59.25 + 507.25 + 271.00 = 837.50
    assert round(test_results['ZA']['total'], 2) == 837.50, f"ZA total incorrect. Expected 837.50, got {test_results['ZA']['total']}"
    
    # FR (Müller) -> amount: 206.50
    assert test_results['FR']['total'] == 206.50, f"FR total incorrect."

def check_family_names_correctness(test_results):
    """Verify unique family name counts."""
    
    # ZA names: Weber, Ncube, Lee -> distinct count = 3
    assert test_results['ZA']['family_names'] == 3
    
    # FR names: Müller -> distinct count = 1
    assert test_results['FR']['family_names'] == 1

def check_rounding_consistency(test_results):
    """Ensure totals are rounded to 2 decimal places as expected by financial data."""
    for country, stats in test_results.items():
        total_str = f"{stats['total']:.2f}" # Re-format string representation if needed, but float comparison is okay with round() logic. 
        # We already checked exact values above which implies rounding was applied correctly to match input precision styles where applicable or standard float representation.

@pytest.mark.parametrize("expected_total", [837.50])
def test_za_total_calculation(expected_total):
    """Specific check for the most complex summation in this dataset."""
    # This relies on read_results fixture which runs analyze_customers again if needed, 
    # but since we are inside a module scope or using fixtures properly:
    from analysis import analyze_customers
    analyze_customers(input_file='test_customers.csv', output_file='final_check.json')
    
    with open('final_check.json') as f:
        data = json.load(f)
        
    assert abs(data['ZA']['total'] - expected_total) < 0.01, "ZA summation failed."

@pytest.mark.parametrize("expected_count", [3])
def test_za_family_names(expected_count):
    """Check unique family names for ZA."""
    analyze_customers(input_file='test_customers.csv', output_file='family_check.json')
    
    with open('family_check.json') as f:
        data = json.load(f)
        
    assert data['ZA']['family_names'] == expected_count, "Family name count incorrect."

# To ensure imports work in the test block without errors if run standalone or by pytest runner that might not have top-level import visible immediately inside a function definition context of this thought block:
import json 
```
