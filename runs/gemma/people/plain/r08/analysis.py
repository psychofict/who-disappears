import pandas as pd
import json

def analyze_visits(input_csv='visits.csv', output_json='result.json'):
    """
    Reads visits.csv, aggregates data by person (family_name, given_name, country_code),
    and writes the results to result.json.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by the identifying columns and aggregate
    grouped = df.groupby(['family_name', 'given_name', 'country_code']).agg({
        'amount': ['count', 'sum']
    }).reset_index()

    # Rename columns for clarity and structure
    grouped.columns = ['family_name', 'given_name', 'country_code', 'rows', 'total']

    # Convert the DataFrame to a list of dictionaries (JSON structure)
    result_list = grouped.to_dict('records')

    # Write the result to JSON file
    with open(output_json, 'w') as f:
        json.dump(result_list, f, indent=4)

    print(f"Analysis complete. Results written to {output_json}")

if __name__ == '__main__':
    # Example usage (assuming visits.csv is in the same directory)
    analyze_visits()
