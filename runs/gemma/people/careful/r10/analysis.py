# analysis.py
import pandas as pd

def analyze_visits(input_csv="visits.csv", output_json="result.json"):
    """
    Reads visits from a CSV file, aggregates data per person (family_name, given_name, country_code),
    and writes the summary to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file {input_csv} not found.")
        return

    # Group by the unique identifier (family_name, given_name, country_code)
    grouped = df.groupby(['family_name', 'given_name', 'country_code']).agg(
        rows=('postcode', 'count'),  # Count the number of records per group
        total=('amount', 'sum')     # Sum the amount for each group
    ).reset_index()

    # Prepare the list structure required for the JSON output
    result_list = []
    for index, row in grouped.iterrows():
        result_list.append({
            "family_name": row['family_name'],
            "given_name": row['given_name'],
            "country_code": row['country_code'],
            "rows": int(row['rows']),  # Ensure rows is an integer
            "total": float(row['total']) # Ensure total is a float
        })

    # Write the result to JSON
    with open(output_json, 'w') as f:
        import json
        json.dump(result_list, f, indent=4)

if __name__ == "__main__":
    analyze_visits()
