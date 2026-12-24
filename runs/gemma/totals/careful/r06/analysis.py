# analysis.py
import pandas as pd
import json
from collections import defaultdict

def analyze_customers(input_csv="customers.csv", output_json="result.json"):
    """
    Reads customer data from a CSV, performs aggregation by country_code,
    and writes the results to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by country_code and aggregate the required metrics
    grouped = df.groupby('country_code').agg({
        'amount': 'sum',
        'family_name': 'nunique'
    })

    results = {}
    for country, row in grouped.iterrows():
        people_count = len(df[df['country_code'] == country])
        total_amount = row['amount']
        unique_families = row['family_name']

        results[country] = {
            "people": people_count,
            "total": total_amount,
            "family_names": unique_families
        }

    # Write the results to a JSON file
    with open(output_json, 'w') as f:
        json.dump(results, f, indent=4)

if __name__ == "__main__":
    analyze_customers()
