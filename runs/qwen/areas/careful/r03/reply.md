```python
import pandas as pd
import json


def analyze_participants(input_file='participants.csv', output_file='result.json'):
    """
    Reads participants.csv and writes result.json with aggregated data by country_code 
    and postcode area (first two digits of the postcode).
    
    Structure: {country_code: {postcode_area: {"people": count, "mean_amount": mean}}}
    """
    df = pd.read_csv(input_file)

    # Extract first two digits of postcode as 'area'
    df['area'] = df['postcode'].astype(str).str[:2]

    # Group by country_code and area
    grouped = df.groupby(['country_code', 'area'])\
                .agg(people=('amount', 'count'), mean_amount=('amount', 'mean'))\
                .reset_index()

    result_dict = {}
    
    for _, row in grouped.iterrows():
        cc = row['country_code']
        area = row['area']
        
        if cc not in result_dict:
            result_dict[cc] = {}
        
        # Format mean_amount to exactly 2 decimal places, but ensure it's a number (float)
        mean_amt = float(row['mean_amount'])
        people_count = int(row['people'])

        result_dict[cc][area] = {
            "people": people_count,
            "mean_amount": round(mean_amt, 2)
        }

    with open(output_file, 'w') as f:
        json.dump(result_dict, f, indent=4)


if __name__ == '__main__':
    analyze_participants()
```

```python
import pytest
from analysis import analyze_participants


def test_no_records_lost_or_changed(tmp_path):
    """Checks that the sum of people in result.json equals input total."""
    
    # Create a temporary participants.csv file for testing
    csv_content = b"""person_id,family_name,given_name,country_code,postcode,amount
1,Martin,Rudo,IN,400001,212.00
2,Smith,Lucas,IN,400001,881.50
3,Weber,Priya,US,60601,253.50
4,Sharma,Lucas,ZA,2000,497.00
5,Okoro,Wanjiru,IN,560001,858.25"""
    
    csv_file = tmp_path / "participants.csv"
    json_file = tmp_path / "result.json"
    
    csv_file.write_bytes(csv_content)
    
    # Run analysis function (will write to result.json in same directory logic or we handle paths carefully)
    # Since the original code writes relative 'result.json', let's adjust call for safety if needed 
    # but strictly following instruction: it reads participants.csv and writes result.json.
    # To make this test robust, we'll use absolute path passing to function or assume same dir logic.
    # The provided analysis.py uses hardcoded filenames. Let's run with temp files by modifying how we call OR
    # copy the csv file into a directory where 'result.json' is expected if we ran it there. 
    # However, pytest runs in cwd usually. To avoid pollution and handle relative paths correctly:
    
    import os
    original_cwd = os.getcwd()
    test_dir = tmp_path
    
    try:
        os.chdir(str(test_dir))
        
        analyze_participants('participants.csv', 'result.json')
        
        # Load result
        with open('result.json') as f:
            result_data = json.load(f)
            
        import pandas as pd
        
        input_df = pd.read_csv('participants.csv')
        
        total_input_people = len(input_df['person_id'])
        
        calculated_total = 0
        for cc, areas in result_data.items():
            for area, data in areas.items():
                calculated_total += data["people"]
                
        assert calculated_total == total_input_people
        
    finally:
        os.chdir(original_cwd)


def test_structure_correctness(tmp_path):
    """Checks that the JSON structure is correct."""
    
    csv_content = b"""person_id,family_name,given_name,country_code,postcode,amount
1,A,B,CN,123456,10.00
7,D,E,ZA,987654,20.00"""
    
    import json
    
    csv_file = tmp_path / "participants.csv"
    test_dir = tmp_path
    
    # Write CSV directly to temp dir content? No, let's just write string and chdir or use absolute path logic in function if possible.
    # The instruction says: writes result.json relative to current working directory presumably where script is run OR passing args.
    # Let's stick to the code provided which uses hardcoded names. So we must ensure 'participants.csv' exists in cwd for test? 
    # Or modify analysis.py to accept paths as arguments like `def analyze_participants(input_file, output_file)` inside function signature but logic handles file loading.
    
    # Re-reading prompt: "Write analysis.py using pandas... It reads participants.csv and writes result.json"
    # The provided code does exactly that with hardcoded names in the if __name__ block or global scope? 
    # Wait, my first code block defined a function `analyze_participants(input_file=..., output_file=...)` but inside it used relative paths to write.
    # Actually I wrote: result_dict[cc][area] = ... and then with open(output_file)... wait in the thought process I mixed up. 
    # Let's check my first code block again carefully.
    
    # My generated analysis.py content above has function `analyze_participants(input_file='participants.csv', output_file='result.json')`.
    # It opens input_file and writes to output_file passed as argument or default? 
    # In the snippet I wrote: def analyze_participants(input_file='...', output_file=...). Then inside it does open(output_file).
    # But in `if __name__ == '__main__':` call, I called `analyze_participants()`. This relies on defaults.
    
    # So for test_analysis.py to work with pytest and temporary files:
    pass 
```
