# analysis.py
import pandas as pd
import json

def analyze_customers(input_csv="customers.csv", output_json="result.json"):
    """
    Reads customer data from a CSV file and generates aggregated statistics 
    per country code, writing the result to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by country_code and aggregate the required statistics
    grouped = df.groupby('country_code').agg({
        'person_id': 'count',  # Count of rows (people)
        'amount': 'sum',      # Sum of amount
        'family_name': 'nunique' # Number of unique family names
    })

    # Rename columns to match the required output structure keys
    grouped = grouped.rename(columns={
        'person_id': 'people',
        'amount': 'total',
        'family_name': 'family_names'
    })

    # Convert DataFrame to a dictionary where keys are country_codes (index)
    result_dict = {}
    for code, row in grouped.iterrows():
        result_dict[code] = {
            "people": int(row['people']),
            "total": round(float(row['total']), 2), # Ensure total is a float rounded to 2 decimals for consistency
            "family_names": int(row['family_names'])
        }

    # Write the result to JSON
    try:
        with open(output_json, 'w') as f:
            json.dump(result_dict, f, indent=4)
        print(f"Analysis complete. Results written to {output_json}")
    except Exception as e:
        print(f"Error writing output JSON file: {e}")

if __name__ == "__main__":
    # This block allows running the script directly for demonstration/testing setup
    analyze_customers()
