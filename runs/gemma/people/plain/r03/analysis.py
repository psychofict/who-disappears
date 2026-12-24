# analysis.py
import pandas as pd
import json

def analyze_visits(input_csv: str, output_json: str):
    """
    Reads visits from a CSV file, aggregates data by person (family_name, given_name, country_code),
    and writes the result to a JSON file.

    Args:
        input_csv: Path to the input CSV file.
        output_json: Path where the resulting JSON list will be written.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file not found at {input_csv}")
        return

    # Group by person identifier and aggregate
    grouped = df.groupby(['family_name', 'given_name', 'country_code']).agg({
        'postcode': 'first',  # Keep one representative postcode, although not strictly required for the output format
        'amount': 'sum'     # Sum of amounts
    }).reset_index()

    # Count the number of rows (visits) for each group
    row_counts = df.groupby(['family_name', 'given_name', 'country_code']).size().reset_index(name='rows')

    # Merge counts back into the grouped data
    results_df = pd.merge(grouped, row_counts, on=['family_name', 'given_name', 'country_code'])

    # Select and rename columns to match the required output structure
    final_output = results_df[[
        'family_name', 
        'given_name', 
        'country_code', 
        'rows', 
        'amount' # This is the 'total'
    ]].rename(columns={'amount': 'total'})

    # Convert DataFrame to list of dictionaries (JSON format)
    result_list = final_output.to_dict('records')

    # Write the result to a JSON file
    with open(output_json, 'w') as f:
        json.dump(result_list, f, indent=4)

if __name__ == '__main__':
    # Example usage (assuming visits.csv exists in the same directory)
    input_file = 'visits.csv'
    output_file = 'result.json'
    analyze_visits(input_file, output_file)
