# analysis.py
import pandas as pd
import json
import os

def analyze_visits(input_file="visits.csv", output_file="result.json"):
    """
    Reads visits from a CSV, aggregates data by person (family_name, given_name, country_code),
    and writes the summary to a JSON file.
    """
    if not os.path.exists(input_file):
        raise FileNotFoundError(f"Input file {input_file} not found.")

    try:
        df = pd.read_csv(input_file)
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    # Ensure necessary columns exist
    required_columns = ['family_name', 'given_name', 'country_code', 'amount']
    if not all(col in df.columns for col in required_columns):
        raise ValueError(f"Input CSV must contain the following columns: {required_columns}")

    # Group by person and calculate aggregates
    analysis = df.groupby(['family_name', 'given_name', 'country_code']).agg({
        'postcode': 'first',  # Keep one representative postcode, although not strictly required for output structure
        'amount': ['count', 'sum']
    }).reset_index()

    # Rename columns for clarity and match desired output structure
    analysis.columns = [
        'family_name', 
        'given_name', 
        'country_code', 
        'rows',  # Count of records
        'total' # Sum of amounts
    ]

    # Convert DataFrame rows to the required list of dictionaries format
    result_list = analysis.to_dict('records')
    
    # Write the result to a JSON file
    try:
        with open(output_file, 'w') as f:
            json.dump(result_list, f, indent=4)
        print(f"Analysis complete. Results written to {output_file}")
    except Exception as e:
        print(f"Error writing JSON file: {e}")


if __name__ == '__main__':
    # Example usage if running the script directly (assuming visits.csv exists)
    analyze_visits()
