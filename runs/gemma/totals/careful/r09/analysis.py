# analysis.py
import pandas as pd
import json

def analyze_customers(input_csv='customers.csv', output_json='result.json'):
    """
    Reads customer data from a CSV file and writes an aggregated analysis to a JSON file,
    grouped by country_code.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return

    # Group by country_code and perform aggregations
    analysis_result = df.groupby('country_code').agg({
        'person_id': 'count',  # Count of rows (people)
        'amount': 'sum',      # Total amount
        'family_name': lambda x: len(x.unique()) # Number of different family names
    }).rename(columns={
        'person_id': 'people',
        'amount': 'total',
        'family_name': 'family_names'
    })

    # Convert the DataFrame to the required dictionary format
    output_data = {}
    for country, row in analysis_result.iterrows():
        output_data[country] = {
            "people": int(row['people']),  # Ensure counts are standard Python ints
            "total": float(row['total']), # Ensure totals are standard floats
            "family_names": int(row['family_names'])
        }

    # Write the result to a JSON file
    with open(output_json, 'w') as f:
        json.dump(output_data, f, indent=4)

if __name__ == '__main__':
    analyze_customers()
