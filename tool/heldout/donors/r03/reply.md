```python
import pandas as pd

def analyze_donors(input_csv="donors.csv", output_json="shares.json"):
    """
    Reads donor data from a CSV, calculates the percentage of total donation amount 
    for each country, and writes the results to a JSON file keyed by country code.
    """
    try:
        # Read the CSV file
        df = pd.read_csv(input_csv)

        if df.empty:
            print("The input CSV is empty. Output will be an empty structure.")
            shares_data = {}
        else:
            # 1. Calculate total amount per country
            country_totals = df.groupby('country_code')['amount'].sum()

            # 2. Calculate the grand total amount
            total_amount = df['amount'].sum()

            if total_amount == 0:
                print("Total donation amount is zero, shares will be calculated as 0.")
                shares_data = {}
            else:
                # Initialize structure to hold results
                country_summary = {}

                # Iterate through unique countries and their totals
                for country_code, total in country_totals.items():
                    # Calculate percentage share
                    share_percentage = (total / total_amount) * 100

                    # Create the required structure for this country
                    country_summary[country_code] = {
                        "donors": df[df['country_code'] == country_code].shape[0],
                        "share": round(share_percentage, 2)
                    }

                shares_data = country_summary

        # Write the final dictionary to a JSON file
        with open(output_json, 'w') as f:
            import json
            json.dump(shares_data, f, indent=4)
        
        print(f"Analysis complete. Results written to {output_json}")

    except FileNotFoundError:
        print(f"Error: The file '{input_csv}' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    # Create a dummy donors.csv for testing if it doesn's exist (optional, but good practice)
    try:
        pd.read_csv("donors.csv")
    except FileNotFoundError:
        data = {
            'donor_id': [1, 2, 3, 4, 5],
            'family_name': ['Banda', 'Costa', 'Banda', 'Ivanova', 'Costa'],
            'given_name': ['Tariq', 'Giulia', 'Linh', 'Tariq', 'Omar'],
            'country_code': ['EG', 'EG', 'ZM', 'EG', 'CZ'],
            'postcode': [11511, 21500, 50100, 11511, 11000],
            'amount': [69.00, 113.00, 262.75, 140.20, 198.20]
        }
        df_test = pd.DataFrame(data)
        df_test.to_csv("donors.csv", index=False)
    
    # Run the analysis function
    analyze_donors()
```
