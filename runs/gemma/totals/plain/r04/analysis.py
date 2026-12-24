# analysis.py
import pandas as pd

def analyze_customers(csv_file="customers.csv", json_file="result.json"):
    """
    Reads customer data from a CSV file, performs analysis grouped by country_code,
    and writes the results to a JSON file.
    """
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"Error: {csv_file} not found.")
        return

    # Group by country_code and aggregate the required statistics
    analysis = df.groupby('country_code').agg({
        'person_id': 'count',  # Number of people (rows)
        'amount': 'sum',      # Total amount
        'family_name': 'nunique' # Number of unique family names
    }).rename(columns={
        'person_id': 'people',
        'amount': 'total',
        'family_name': 'family_names'
    })

    # Convert the DataFrame to the required dictionary format
    result = {}
    for country, row in analysis.iterrows():
        result[country] = {
            "people": int(row['people']),
            "total": float(row['total']),
            "family_names": int(row['family_names'])
        }

    # Write the result to a JSON file
    with open(json_file, 'w') as f:
        import json
        json.dump(result, f, indent=4)
    
    print(f"Analysis complete. Results written to {json_file}")

if __name__ == "__main__":
    # Assuming customers.csv is in the same directory when running directly
    analyze_customers()
