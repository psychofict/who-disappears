# analysis.py
import pandas as pd
import json

def analyze_visits(input_csv='visits.csv', output_json='result.json'):
    """
    Reads visit data from a CSV file, aggregates the data by person (family_name, given_name, country_code),
    and writes the summary to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return

    # Group by person and calculate aggregation
    grouped = df.groupby(['family_name', 'given_name', 'country_code']).agg(
        rows=('postcode', 'size'),  # Count the number of rows for each group
        total=('amount', 'sum')     # Sum the amounts for each group
    ).reset_index()

    # Convert DataFrame to the required list of dictionaries format
    result = grouped.to_dict('records')

    # Write the result to a JSON file
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)

if __name__ == '__main__':
    analyze_visits()
