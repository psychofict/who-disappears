# analysis.py
import pandas as pd
import json

def analyze_customers(input_csv='customers.csv', output_json='result.json'):
    """
    Reads customer data from a CSV file and performs analysis grouped by country_code,
    writing the results to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by country_code and calculate the required metrics
    analysis = df.groupby('country_code').agg({
        'person_id': 'count',  # Count of rows (people)
        'amount': 'sum',      # Sum of amounts
        'family_name': 'nunique' # Number of unique family names
    }).reset_index()

    # Rename columns to match the desired output structure
    analysis.rename(columns={
        'person_id': 'people',
        'amount': 'total',
        'family_name': 'family_names'
    }, inplace=True)

    # Convert DataFrame to the required dictionary format: {country_code: {...}}
    result = {}
    for index, row in analysis.iterrows():
        cc = row['country_code']
        result[cc] = {
            "people": int(row['people']),
            "total": round(float(row['total']), 2),  # Ensure total is rounded to two decimal places for currency consistency
            "family_names": int(row['family_names'])
        }

    # Write the result to a JSON file
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)

if __name__ == '__main__':
    analyze_customers()
