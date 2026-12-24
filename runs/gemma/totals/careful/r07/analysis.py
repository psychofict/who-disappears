# analysis.py

import pandas as pd
import json
from typing import Dict, Any

def analyze_customers(input_csv: str, output_json: str):
    """
    Reads customer data from a CSV file and generates an aggregated summary per country code.

    Args:
        input_csv (str): Path to the input customers.csv file.
        output_json (str): Path where the result should be written as result.json.
    """
    try:
        # Read the CSV file into a pandas DataFrame
        df = pd.read_csv(input_csv)

        # Group by country_code and perform aggregations
        grouped = df.groupby('country_code').agg(
            people=('person_id', 'size'),  # Count of rows (number of people)
            total=('amount', 'sum'),      # Sum of the amount
            family_names=('family_name', 'nunique') # Number of unique family names
        ).reset_index()

        # Convert DataFrame to the desired dictionary format
        result: Dict[str, Any] = {}
        for index, row in grouped.iterrows():
            country_code = row['country_code']
            result[country_code] = {
                "people": int(row['people']),  # Ensure people count is an integer
                "total": float(row['total']),   # Ensure total is a float
                "family_names": int(row['family_names']) # Ensure family names count is an integer
            }

        # Write the result dictionary to a JSON file
        with open(output_json, 'w') as f:
            json.dump(result, f, indent=4)

    except FileNotFoundError:
        print(f"Error: Input file not found at {input_csv}")
    except Exception as e:
        print(f"An error occurred during analysis: {e}")

if __name__ == '__main__':
    # Example usage (assuming customers.csv is in the same directory)
    INPUT_FILE = 'customers.csv'
    OUTPUT_FILE = 'result.json'
    analyze_customers(INPUT_FILE, OUTPUT_FILE)
