import json
from collections import defaultdict

def analyze_visits(input_file="visits.csv", output_file="result.json"):
    """
    Reads visits.csv and aggregates data by person (family_name, given_name, country_code).
    Outputs result.json with the required structure.
    
    Structure: [{"family_name": ..., "given_name": ..., "country_code": ..., 
                  "rows": int, "total": float}, ...]
    """
    import pandas as pd
    
    # Read CSV file (skip header is default)
    df = pd.read_csv(input_file)

    # Group by family_name, given_name, country_code and aggregate rows count & sum amount
    grouped = df.groupby(['family_name', 'given_name', 'country_code'])['amount'].agg(
        row_count=('amount', 'count'), 
        total_amount=('amount', 'sum')
    ).reset_index()

    # Rename columns to match expected output format exactly
    result_list = []
    
    for _, row in grouped.iterrows():
        entry = {
            "family_name": row['family_name'],
            "given_name": row['given_name'],
            "country_code": row['country_code'],
            "rows": int(row['row_count']),  # Ensure it's an integer
            "total": float(row['total_amount'])  # Ensure it's a number (float)
        }
        result_list.append(entry)

    # Write to JSON file. Using indent for readability, but compact is also fine if needed.
    with open(output_file, 'w') as f:
        json.dump(result_list, f, indent=2)

if __name__ == "__main__":
    analyze_visits()
