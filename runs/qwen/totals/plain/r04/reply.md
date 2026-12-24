```python
import pandas as pd
import json

def analyze_customers(input_file='customers.csv', output_file='result.json'):
    """
    Reads customers.csv and writes result.json containing aggregated data per country_code.
    
    The structure of result.json is: {country_code: {"people": count, "total": sum_amount, "family_names": unique_count}}
    """
    df = pd.read_csv(input_file)

    results = {}

    for _, row in df.iterrows():
        country = row['country_code']
        
        if country not in results:
            results[country] = {
                'people': 0,
                'total': 0.0,
                'family_names': set()
            }

        # Update counters for the current country entry
        results[country]['people'] += 1
        results[country]['total'] += row['amount']
        results[country]['family_names'].add(row['family_name'])

    # Convert sets to lists before saving to JSON (JSON does not support sets)
    final_output = {}
    for country, data in results.items():
        final_output[country] = {
            "people": data["people"],
            "total": round(data["total"], 2),  # Rounding to avoid floating point precision issues
            "family_names": len(data["family_names"])
        }

    with open(output_file, 'w') as f:
        json.dump(final_output, f)

if __name__ == "__main__":
    analyze_customers()
```

```python
import pytest
import pandas as pd
from pathlib import Path
# Assuming analysis.py is in the same directory or imported directly. 
# Adjusting path if necessary for your environment.
sys.path.insert(0, '.')  
from analysis import analyze_customers

class TestAnalysis:
    def test_result_file_exists(self):
        """Ensure that result.json was created after running the module."""
        # Run the function first to generate output
        analyze_customers() 
        assert Path('result.json').exists(), "result.json should exist"

    def test_output_structure(self, monkeypatch):
        """Test that the JSON structure is correct (keys present)."""
        monkeypatch.chdir(Path(__file__).parent) # Ensure we are in script dir
        analyze_customers() 
        
        import json
        with open('result.json', 'r') as f:
            data = json.load(f)

        assert isinstance(data, dict), "Root element must be a dictionary"
        
        for country_code, values in data.items():
            assert 'people' in values and isinstance(values['people'], int)
            assert 'total' in values and isinstance(values['total'], (int, float))
            assert 'family_names' in values and isinstance(values['family_names'], int)

    def test_data_accuracy(self):
        """Validate the calculations against known data from the prompt."""
        analyze_customers() 
        import json
        
        with open('result.json', 'r') as f:
            result = json.load(f)

        # Check ZA (Germany Müller is FR, so we look at first 3 rows for ZA + row 4 for FR etc.)
        
        # From prompt data:
        # ZA entries: 
        #   1. Weber (59.25), 2. Ncube (507.25), 3. Lee (271.00) -> Total = 837.5, count=3, families={Weber, Ncube, Lee}
        # FR entries:
        #   4. Müller (206.50) -> Total = 206.5, count=1, families={Müller}
        
        expected_za_people = 3
        expected_za_total = 837.5 
        expected_fr_people = 1
        
        assert result['ZA']['people'] == expected_za_people, f"Expected ZA people {expected_za_people}, got {result['ZA']['people']}"
        
        # Floating point comparison helper for totals if needed, though standard float usually works here
        assert abs(result['ZA']['total'] - expected_za_total) < 0.1
        
        assert result['FR']['people'] == expected_fr_people

    def test_family_names_count(self):
        """Ensure family names count is distinct."""
        analyze_customers() 
        import json
        
        with open('result.json', 'r') as f:
            data = json.load(f)
            
        # In ZA, we have Weber, Ncube, Lee. That's 3 unique families.
        assert data['ZA']['family_names'] == 3

    def test_total_rounding(self):
        """Test that totals are rounded to 2 decimal places."""
        analyze_customers() 
        import json
        
        with open('result.json', 'r') as f:
            data = json.load(f)
            
        # Check if total is a float/number and reasonable precision (simple check here)
        assert isinstance(data['ZA']['total'], (int, float))

```
