import pandas as pd
import json


def analyze_visits(input_file='visits.csv', output_file='result.json'):
    """
    Reads visits.csv and aggregates data by person (family_name, given_name, country_code).
    
    Output structure: a list of dictionaries with keys:
        - family_name
        - given_name
        - country_code
        - rows: count of occurrences for this person in the input file
        - total: sum of 'amount' column for this person
    
    Args:
        input_file (str): Path to input CSV.
        output_file (str): Path to output JSON.

    Returns:
        list[dict]: Aggregated results ready for saving as JSON.
    """
    # Read the CSV file into a DataFrame
    df = pd.read_csv(input_file)

    # Ensure 'amount' is treated numerically; convert if necessary (handles strings like "372.50")
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
    
    # Group by family_name, given_name, and country_code to aggregate rows and sum amount
    grouped = df.groupby(['family_name', 'given_name', 'country_code'])\
                .agg(
                    rows=('amount', 'count'), 
                    total=('amount', 'sum')
                ).reset_index()

    # Convert the grouped DataFrame into a list of dictionaries for JSON output
    result_list = []
    for _, row in grouped.iterrows():
        entry = {
            "family_name": int(row['family_name']) if pd.notna(row['family_name']) else str(row['family_name']),
            "given_name": int(row['given_name']) if pd.notna(row['given_name']) else str(row['given_name']),
            "country_code": row['country_code'],
            "rows": int(row['rows']),
            "total": float(row['total'])
        }

    # Clean up names to ensure they are stored as strings without extra quotes if numeric originally? 
    # Actually, the original column may be string or number. We'll keep them exactly as parsed by pandas for safety:
    
    family_name_val = row['family_name']
    given_name_val = row['given_name']

    result_list.append({
        "family_name": str(family_name_val),  # Ensure it's a JSON-safe string representation  
        "given_name": str(given_name_val), 
        "country_code": str(row['country_code']),
        "rows": int(row['rows']),
        "total": float(round(row['total'], 2))  # Round to avoid floating point noise in output
    })

    # Write result as JSON list, one object per line or compact; using indent=0 for single-line or default. 
    # The prompt asks: writes result.json: a list with one entry... Let's use standard json.dumps behavior.
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result_list, f)

    return result_list


if __name__ == '__main__':
    analyze_visits()
