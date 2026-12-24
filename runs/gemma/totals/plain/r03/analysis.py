import pandas as pd

def analyze_customers(input_csv="customers.csv", output_json="result.json"):
    """
    Reads customer data from a CSV file and writes aggregated analysis to a JSON file.

    The aggregation is done by country_code, providing:
    - number of people (rows)
    - total amount spent
    - count of unique family names
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return

    # Group by country_code and calculate the required metrics
    analysis = df.groupby('country_code').agg({
        'person_id': 'count',  # Count of people (rows)
        'amount': 'sum',      # Total amount
        'family_name': 'nunique' # Number of different family names
    }).rename(columns={
        'person_id': 'people',
        'amount': 'total',
        'family_name': 'family_names'
    })

    # Convert the DataFrame to the desired dictionary format
    result = {}
    for country, row in analysis.iterrows():
        result[country] = {
            "people": int(row['people']),
            "total": float(row['total']),
            "family_names": int(row['family_names'])
        }

    # Write the result to a JSON file
    import json
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)
    print(f"Analysis successfully written to {output_json}")

if __name__ == '__main__':
    analyze_customers()
