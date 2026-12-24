# analysis.py
import pandas as pd

def analyze_visits(input_file="visits.csv", output_file="result.json"):
    """
    Reads visits data, aggregates records by person (family_name, given_name, country_code),
    and writes the summary to a JSON file.
    """
    try:
        df = pd.read_csv(input_file)
    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found.")
        return

    # Group by person and calculate required aggregations
    grouped = df.groupby(['family_name', 'given_name', 'country_code']).agg({
        'amount': ['count', 'sum']
    }).reset_index()

    # Rename columns for clarity
    grouped.columns = ['family_name', 'given_name', 'country_code', 'rows', 'total']

    # Convert numeric types (if they were read as objects due to mixed types)
    grouped['rows'] = grouped['rows'].astype(int)
    grouped['total'] = grouped['total'].astype(float)

    # Prepare the list of dictionaries structure required for JSON output
    results_list = []
    for _, row in grouped.iterrows():
        results_list.append({
            "family_name": row['family_name'],
            "given_name": row['given_name'],
            "country_code": row['country_code'],
            "rows": int(row['rows']),
            "total": float(row['total'])
        })

    # Write the list to JSON
    import json
    with open(output_file, 'w') as f:
        json.dump(results_list, f, indent=4)

if __name__ == "__main__":
    analyze_visits()
