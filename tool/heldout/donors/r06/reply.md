```python
import pandas as pd
import json

def analyze_donations(input_file="donors.csv", output_file="shares.json"):
    """
    Reads donor data from a CSV, calculates donation shares by country, and writes the result to a JSON file.
    """
    try:
        # Read the donors CSV file
        df = pd.read_csv(input_file)

        # Ensure 'amount' is numeric
        df['amount'] = pd.to_numeric(df['amount'])

        # 1. Calculate total amount donated across all countries
        total_amount = df['amount'].sum()

        if total_amount == 0:
            print("Warning: Total donation amount is zero. Shares will be calculated as 0.")
            country_summary = {}
        else:
            # Group by country_code to get the count of donors and the sum of amounts per country
            country_stats = df.groupby('country_code').agg(
                donors=('donor_id', 'count'),
                total_amount_contributed=('amount', 'sum')
            )

            # Calculate the percentage share for each country
            country_stats['share'] = (country_stats['total_amount_contributed'] / total_amount) * 100

            # Format the output structure
            shares_data = {}
            for country, row in country_stats.iterrows():
                shares_data[country] = {
                    "donors": int(row['donors']),
                    "share": round(row['share'], 2)
                }

        # Write the results to shares.json
        with open(output_file, 'w') as f:
            json.dump(shares_data, f, indent=4)
        
        print(f"Analysis complete. Results written to {output_file}")

    except FileNotFoundError:
        print(f"Error: The file '{input_file}' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    # Create a dummy donors.csv for testing purposes if it doesn't exist (optional, but helpful)
    try:
        pd.read_csv("donors.csv")
    except FileNotFoundError:
        print("Creating a dummy donors.csv for execution...")
        data = {
            'donor_id': [1, 2, 3, 4, 5],
            'family_name': ['Banda', 'Costa', 'Banda', 'Ivanova', 'Costa'],
            'given_name': ['Tariq', 'Giulia', 'Linh', 'Tariq', 'Omar'],
            'country_code': ['EG', 'EG', 'ZM', 'EG', 'CZ'],
            'postcode': ['11511', '21500', '50100', '11511', '11000'],
            'amount': [69.00, 113.00, 262.75, 140.20, 198.20]
        }
        dummy_df = pd.DataFrame(data)
        dummy_df.to_csv("donors.csv", index=False)
        print("Dummy file created.")


    analyze_donations()
```
