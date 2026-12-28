```python
import pandas as pd

def analyze_donations(input_csv="donors.csv", output_json="shares.json"):
    """
    Reads donor data from a CSV file and calculates the donation share percentage 
    for each country, saving the results to a JSON file.
    """
    try:
        # Read the donors CSV file
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: The file {input_csv} was not found.")
        return

    # 1. Calculate total donations per country and total overall donation amount
    country_summary = df.groupby('country_code')['amount'].agg(['sum', 'count']).reset_index()
    total_donation_amount = df['amount'].sum()

    if total_donation_amount == 0:
        print("Warning: Total donation amount is zero, cannot calculate shares.")
        shares_data = {}
    else:
        # Calculate the percentage share for each country
        country_summary['share'] = (country_summary['sum'] / total_donation_amount) * 100

        # Format the required output structure
        shares_data = {}
        for index, row in country_summary.iterrows():
            country_code = row['country_code']
            shares_data[country_code] = {
                "donors": int(row['count']),  # Number of rows (donors)
                "share": round(row['share'], 2) # Percentage share rounded to two decimals
            }

    # Write the results to a JSON file
    try:
        with open(output_json, 'w') as f:
            import json
            json.dump(shares_data, f, indent=4)
        print(f"Successfully analyzed data and wrote results to {output_json}")
    except Exception as e:
        print(f"An error occurred while writing the JSON file: {e}")

if __name__ == "__main__":
    # To make this runnable, we create a dummy donors.csv based on the example provided
    data = {
        'donor_id': [1, 2, 3, 4, 5],
        'family_name': ['Banda', 'Costa', 'Banda', 'Ivanova', 'Costa'],
        'given_name': ['Tariq', 'Giulia', 'Linh', 'Tariq', 'Omar'],
        'country_code': ['EG', 'EG', 'ZM', 'EG', 'CZ'],
        'postcode': [11511, 21500, 50100, 11511, 11000],
        'amount': [69.00, 113.00, 262.75, 140.20, 198.20]
    }
    dummy_df = pd.DataFrame(data)
    dummy_df.to_csv("donors.csv", index=False)

    # Run the analysis
    analyze_donations()
```
