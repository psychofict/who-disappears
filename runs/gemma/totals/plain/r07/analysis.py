import pandas as pd
import json
from typing import Dict

def analyze_customers(csv_filepath: str) -> Dict[str, Dict]:
    """
    Reads customer data from a CSV file and performs analysis grouped by country code.

    Args:
        csv_filepath: The path to the customers.csv file.

    Returns:
        A dictionary where keys are country codes and values contain aggregated statistics.
    """
    try:
        df = pd.read_csv(csv_filepath)
    except FileNotFoundError:
        raise FileNotFoundError(f"Error: The file {csv_filepath} was not found.")
    except Exception as e:
        raise IOError(f"An error occurred while reading the CSV file: {e}")

    # Group by country_code and aggregate the required metrics
    analysis = df.groupby('country_code').agg(
        people=('person_id', 'count'),  # Count of rows per group
        total=('amount', 'sum'),       # Sum of amounts per group
        family_names=('family_name', 'nunique') # Number of unique family names per group
    ).reset_index()

    # Convert the DataFrame to the desired JSON structure (dictionary keyed by country_code)
    result = {}
    for index, row in analysis.iterrows():
        country_code = row['country_code']
        result[country_code] = {
            "people": int(row['people']),
            "total": round(float(row['total']), 2), # Ensure total is a standard float/rounded
            "family_names": int(row['family_names'])
        }

    return result

if __name__ == '__main__':
    # Example usage: analysis.py expects customers.csv to be in the same directory
    input_file = 'customers.csv'
    output_file = 'result.json'

    try:
        analysis_data = analyze_customers(input_file)
        with open(output_file, 'w') as f:
            json.dump(analysis_data, f, indent=4)
        print(f"Analysis complete. Results written to {output_file}")
    except Exception as e:
        print(f"An error occurred during execution: {e}")
