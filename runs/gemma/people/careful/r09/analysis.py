# analysis.py
import pandas as pd
import json

def analyze_visits(input_csv="visits.csv", output_json="result.json"):
    """
    Reads visits from a CSV file, aggregates the data by person (family_name, given_name, country_code),
    and writes the summary to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by person and aggregate
    grouped = df.groupby(['family_name', 'given_name', 'country_code']).agg(
        rows=('amount', 'count'),
        total=('amount', 'sum')
    ).reset_index()

    # Convert DataFrame to the required list of dictionaries format
    result_list = grouped.to_dict('records')

    # Format output to match the specific structure requested (though pandas handles most of it)
    formatted_output = []
    for record in result_list:
        formatted_output.append({
            "family_name": record['family_name'],
            "given_name": record['given_name'],
            "country_code": record['country_code'],
            "rows": int(record['rows']),  # Ensure rows is an integer
            "total": float(record['total']) # Ensure total is a float
        })

    # Write the result to JSON
    with open(output_json, 'w') as f:
        json.dump(formatted_output, f, indent=4)
    print(f"Analysis complete. Results written to {output_json}")

if __name__ == "__main__":
    # This block allows the script to be run directly for testing/usage if visits.csv exists
    analyze_visits()
