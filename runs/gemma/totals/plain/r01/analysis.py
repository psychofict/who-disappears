# analysis.py
import pandas as pd
from typing import Dict

def analyze_customers(csv_file_path: str = 'customers.csv', json_output_path: str = 'result.json') -> None:
    """
    Reads customer data from a CSV, performs aggregation by country code, 
    and writes the results to a JSON file.

    Args:
        csv_file_path: Path to the input customers.csv file.
        json_output_path: Path where the result.json file will be written.
    """
    try:
        df = pd.read_csv(csv_file_path)
    except FileNotFoundError:
        print(f"Error: The file {csv_file_path} was not found.")
        return

    # Group by country_code and calculate required metrics
    analysis = df.groupby('country_code').agg({
        'person_id': 'count',  # Count of rows (number of people)
        'amount': 'sum',      # Sum of amount
        'family_name': lambda x: len(x.unique()) # Number of different family names
    }).rename(columns={
        'person_id': 'people',
        'amount': 'total',
        'family_name': 'family_names'
    })

    # Convert the DataFrame to the desired dictionary format
    result = {}
    for country, row in analysis.iterrows():
        result[country] = {
            "people": int(row['people']),  # Ensure integer type for JSON compatibility
            "total": float(row['total']), # Ensure float type for JSON compatibility
            "family_names": int(row['family_names'])
        }

    # Write the result to a JSON file
    try:
        import json
        with open(json_output_path, 'w') as f:
            json.dump(result, f, indent=4)
        print(f"Analysis complete. Results written to {json_output_path}")
    except IOError as e:
        print(f"Error writing to JSON file: {e}")

if __name__ == '__main__':
    # This block allows running the script directly for testing/demonstration, 
    # assuming customers.csv exists in the same directory.
    analyze_customers()
