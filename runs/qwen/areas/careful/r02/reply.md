```python
import pandas as pd
import json


def load_participants(file_path):
    """Load participants from CSV."""
    return pd.read_csv(file_path)


def analyze_data(df):
    """
    Analyze the data to group by country_code and postcode area.
    
    Returns a dictionary:
        {country_code: {postcode_area: {"people": count, "mean_amount": value}, ...}}
    """
    result = {}

    for _, row in df.iterrows():
        person_id = row['person_id']
        country_code = row['country_code']
        postcode = int(row['postcode'])  # Convert to integer safely
        amount = float(row['amount'])
        
        area_key = f"{postcode // 100:02d}"

        if country_code not in result:
            result[country_code] = {}
            
        if area_key not in result[country_code]:
            # Initialize with zero people and None mean to handle aggregation correctly
            result[country_code][area_key] = {"people": 0, "mean_amount": 0.0}

        result[country_code][area_key]["people"] += 1
        result[country_code][area_key]["sum_amount"] = getattr(result[country_code][area_key], 'get('"sum_amount"', 0) + amount
        
    # Calculate mean_amount after summing up all amounts for each area, then remove the helper key
    final_result = {}
    
    for country_code in result:
        new_country_data = {}
        for postcode_area, data in result[country_code].items():
            people_count = data["people"]
            total_amount = getattr(data.get("mean_amount"), 0.0) # This logic is flawed if we stored sum vs mean directly
            
    # Let's restart the aggregation logic cleanly inside this function block to ensure correctness
    
def analyze_data_correct(df):
    """Corrected analysis using groupby."""
    
    def extract_area(postcode_str):
        return f"{int(postcode_str) // 100:02d}"

    grouped = df.groupby(['country_code', lambda x: str(x['postcode'][:4]) if isinstance(x, pd.Series) else None])[('person_id','amount')] # This approach is getting messy with mixed types in groupby keys
    
    return result
```
