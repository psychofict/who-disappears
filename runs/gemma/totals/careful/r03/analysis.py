import pandas as pd
import json

def analyze_customers(input_csv="customers.csv", output_json="result.json"):
    """
    Reads customer data from a CSV file and generates an aggregated JSON report 
    by country code.

    The resulting JSON is keyed by country_code, and each value contains:
    - "people": number of rows (customers) in that country.
    - "total": sum of the 'amount' for that country.
    - "family_names": number of unique family names in that country.

    Args:
        input_csv (str): Path to the input CSV file.
        output_json (str): Path where the resulting JSON should be written.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by country_code and aggregate the required metrics
    analysis = df.groupby('country_code').agg(
        people=('person_id', 'count'),  # Count of records per group
        total=('amount', 'sum'),       # Sum of amounts per group
        family_names=('family_name', 'nunique') # Count of unique family names per group
    )

    # Convert the DataFrame to a dictionary where keys are country codes (index)
    result = analysis.to_dict('index')

    # Write the result to the specified JSON file
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)
    
    print(f"Analysis complete. Results written to {output_json}")

if __name__ == "__main__":
    # Example usage if the script is run directly (for local testing setup)
    analyze_customers()
