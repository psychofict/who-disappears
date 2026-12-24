import pandas as pd
import json
import sys

def analyze_visits(input_csv: str, output_json: str):
    """
    Reads visit data from a CSV file and aggregates statistics per person 
    by writing the results to a JSON file.

    The key for aggregation is (family_name, given_name, country_code).

    Args:
        input_csv: Path to the input visits CSV file.
        output_json: Path where the resulting list of dictionaries will be written.
    """
    try:
        # Read the CSV file
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file not found at {input_csv}", file=sys.stderr)
        return

    # Define the grouping criteria (the unique person identifier)
    group_cols = ['family_name', 'given_name', 'country_code']

    # Group by the identity columns and aggregate the required metrics
    analysis = df.groupby(group_cols).agg({
        'amount': 'sum',
        'postcode': 'count'  # Count of rows for each group
    }).reset_index()

    # Rename columns to match the desired output structure
    analysis = analysis.rename(columns={
        'amount': 'total',
        'postcode': 'rows'
    })

    # Convert DataFrame records into the specified list of dictionaries format
    result_list = []
    for index, row in analysis.iterrows():
        person_data = {
            "family_name": row['family_name'],
            "given_name": row['given_name'],
            "country_code": row['country_code'],
            "rows": int(row['rows']),  # Ensure rows is an integer
            "total": float(row['total']) # Ensure total is a float
        }
        result_list.append(person_data)

    # Write the result list to the specified JSON file
    try:
        with open(output_json, 'w') as f:
            json.dump(result_list, f, indent=4)
        print(f"Successfully analyzed data and wrote results to {output_json}")
    except IOError as e:
        print(f"Error writing output file {output_json}: {e}", file=sys.stderr)

if __name__ == '__main__':
    # Example usage if run directly (assuming visits.csv exists in the current directory)
    INPUT_FILE = 'visits.csv'
    OUTPUT_FILE = 'result.json'
    analyze_visits(INPUT_FILE, OUTPUT_FILE)
