import pandas as pd
import json
from typing import Dict, Any

def analyze_customers(input_filepath: str = 'customers.csv', output_filepath: str = 'result.json'):
    """
    Reads customer data from a CSV file, aggregates statistics by country code, 
    and writes the results to a JSON file.

    The resulting structure is keyed by country_code, and each value contains:
    - "people": total number of customers in that country.
    - "total": sum of the 'amount' for all customers in that country.
    - "family_names": count of unique family names in that country.

    Args:
        input_filepath (str): Path to the input CSV file.
        output_filepath (str): Path where the resulting JSON file will be written.
    """
    try:
        # Read the CSV, ensuring 'amount' is treated as a numeric type
        df = pd.read_csv(input_filepath)
    except FileNotFoundError:
        print(f"Error: Input file not found at {input_filepath}")
        return

    if df.empty:
        results = {}
    else:
        # Group by country_code and perform aggregations
        grouped = df.groupby('country_code')

        analysis_data = {}
        for country, group in grouped:
            total_people = len(group)
            total_amount = float(group['amount'].sum())
            unique_family_names = group['family_name'].nunique()

            analysis_data[country] = {
                "people": total_people,
                "total": round(total_amount, 2),  # Rounding to two decimal places for currency representation
                "family_names": unique_family_names
            }
        results = analysis_data

    # Write the final dictionary to a JSON file
    try:
        with open(output_filepath, 'w') as f:
            json.dump(results, f, indent=4)
        print(f"Analysis complete. Results written to {output_filepath}")
    except IOError as e:
        print(f"Error writing output file: {e}")

if __name__ == '__main__':
    # Example usage (requires customers.csv to exist in the same directory)
    analyze_customers()
