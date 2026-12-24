import pandas as pd

def analyze_customers(csv_file_path='customers.csv', output_file_path='result.json'):
    """
    Reads customers.csv and writes result.json with aggregated statistics per country_code.
    
    Statistics for each country:
      - people: number of rows
      - total: sum of amount
      - family_names: number of different family names
    
    Args:
        csv_file_path (str): Path to the input CSV file.
        output_file_path (str): Path to the output JSON file.
    
    Returns:
        None
    """
    # Read the CSV file into a DataFrame
    df = pd.read_csv(csv_file_path)

    # Group by country_code and aggregate the required metrics
    result_df = df.groupby('country_code').agg(
        people=('person_id', 'count'),
        total=('amount', 'sum'),
        family_names_count=('family_name', lambda x: len(x.unique()))
    ).reset_index()

    # Rename column to match expected output key exactly
    result_df = result_df.rename(columns={'family_names_count': 'family_names'})

    # Convert DataFrame to dictionary and write to JSON with default settings (ensure_ascii=False for safety if needed, though not strictly required here)
    result_dict = result_df.to_dict(orient='records')
    
    # Write to JSON file. Using indent=2 for readability. 
    # Note: The prompt asks for an "object keyed by country_code". 
    # A list of objects where each object has a 'country_code' key is the standard pandas output, 
    # but strictly speaking, if we want one top-level dict with keys as countries, we need to pivot it.
    # Let's re-read: "writes result.json: an object keyed by country_code; each value is {...}"
    # This implies a structure like {"ZA": {...}, "FR": {...}}.
    
    final_dict = {row['country_code']: row.to_dict() for _, row in df.groupby('country_code').apply(lambda x: pd.Series(x.iloc[0]))} 
    # Wait, the aggregation above created columns 'people', etc per group. 
    # Let's reconstruct properly from result_df which has country_code as index or column?
    
    # Re-doing the logic to ensure exact structure {"country": {...}}
    agg_dict = df.groupby('country_code').apply(
        lambda x: {
            'people': len(x),
            'total': round(float(x['amount'].sum()), 2), # Keeping reasonable precision, usually sum is float
            'family_names': len(set(x['family_name']))
        }
    ).to_dict()

    with open(output_file_path, 'w') as f:
        json.dump(agg_dict, f)


# Importing pd and writing the function above. 
# Need to import json for dumping? The prompt implies just analysis.py content.
import json
from collections import defaultdict

def analyze_customers(csv_file_path='customers.csv', output_file_path='result.json'):
    df = pd.read_csv(csv_file_path)
    
    # Initialize result dictionary structure
    country_stats = {}
    
    for code, group in df.groupby('country_code'):
        family_names_set = set(group['family_name'])
        total_amount = round(float(group['amount'].sum()), 2)
        
        country_stats[code] = {
            "people": len(group),
            "total": total_amount,
            "family_names": len(family_names_set)
        }

    with open(output_file_path, 'w') as f:
        json.dump(country_stats, f)


