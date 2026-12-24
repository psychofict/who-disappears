import pandas as pd
import json

def analyze_customers(csv_file="customers.csv", json_file="result.json"):
    """
    Reads customer data from a CSV file and performs analysis grouped by country code.

    Writes the results to a JSON file where keys are country codes, and values contain:
    - "people": total number of customers in that country.
    - "total": sum of amounts for all customers in that country.
    - "family_names": count of unique family names in that country.

    Args:
        csv_file (str): Path to the input CSV file.
        json_file (str): Path where the resulting JSON should be saved.
    """
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"Error: The file {csv_file} was not found.")
        return

    # Group by country_code and aggregate the required metrics
    analysis = df.groupby('country_code').agg(
        people=('person_id', 'size'),  # Count of rows (customers)
        total=('amount', 'sum'),      # Sum of amounts
        family_names=('family_name', 'nunique') # Count of unique family names
    ).reset_index()

    # Convert the DataFrame to the desired dictionary format
    result = {}
    for index, row in analysis.iterrows():
        country_code = row['country_code']
        result[country_code] = {
            "people": int(row['people']),
            "total": round(float(row['total']), 2),  # Ensure total is a float/rounded
            "family_names": int(row['family_names'])
        }

    # Write the result to a JSON file
    with open(json_file, 'w') as f:
        json.dump(result, f, indent=4)

if __name__ == "__main__":
    analyze_customers()
