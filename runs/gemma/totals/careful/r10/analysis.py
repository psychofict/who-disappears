# analysis.py
import pandas as pd

def analyze_customers(input_csv="customers.csv", output_json="result.json"):
    """
    Reads customer data from a CSV file and aggregates statistics by country code,
    writing the results to a JSON file.

    The resulting JSON structure is:
    {
        "COUNTRY_CODE": {
            "people": number of rows,
            "total": sum of amount,
            "family_names": number of different family names
        },
        ...
    }
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by country_code and aggregate the required metrics
    grouped = df.groupby('country_code').agg(
        people=('person_id', 'count'),
        total=('amount', 'sum'),
        family_names=('family_name', 'nunique')
    )

    # Convert DataFrame to dictionary structure matching the requirement
    result = {}
    for country, row in grouped.iterrows():
        result[country] = {
            "people": int(row['people']),  # Ensure count is standard integer type
            "total": float(row['total']), # Ensure total is standard float type
            "family_names": int(row['family_names'])
        }

    # Write the result to a JSON file
    with open(output_json, 'w') as f:
        import json
        json.dump(result, f, indent=4)

if __name__ == "__main__":
    analyze_customers()
