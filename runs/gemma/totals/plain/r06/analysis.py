# analysis.py
import pandas as pd
import json

def analyze_customers(input_csv='customers.csv', output_json='result.json'):
    """
    Reads customer data from a CSV file and performs an analysis by country code,
    writing the results to a JSON file.

    The result is structured as:
    {
        "COUNTRY_CODE": {
            "people": number of rows,
            "total": sum of amount,
            "family_names": number of different family names
        }, ...
    }
    """
    try:
        # Read the CSV file
        df = pd.read_csv(input_csv)

        if df.empty:
            results = {}
            with open(output_json, 'w') as f:
                json.dump(results, f)
            return

        # Group by country_code and calculate required aggregations
        analysis = df.groupby('country_code').agg({
            'person_id': 'count',  # Count of people (rows)
            'amount': 'sum',      # Total amount spent
            'family_name': 'nunique' # Number of unique family names
        }).rename(columns={
            'person_id': 'people',
            'amount': 'total',
            'family_name': 'family_names'
        })

        # Convert the DataFrame to the required dictionary format
        results = {}
        for country, row in analysis.iterrows():
            results[country] = {
                "people": int(row['people']),
                "total": round(float(row['total']), 2),  # Round total amount
                "family_names": int(row['family_names'])
            }

        # Write the results to a JSON file
        with open(output_json, 'w') as f:
            json.dump(results, f, indent=4)
        print(f"Analysis complete. Results written to {output_json}")

    except FileNotFoundError:
        print(f"Error: The input file '{input_csv}' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred during analysis: {e}")

if __name__ == '__main__':
    # Example usage if the script is run directly (requires customers.csv)
    analyze_customers()
