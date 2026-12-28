```python
import pandas as pd
import json

def analyze_donations(csv_file="donors.csv", json_file="shares.json"):
    """
    Reads donors.csv, calculates donation shares by country_code, and writes the result to shares.json.

    Args:
        csv_file (str): The path to the input CSV file containing donor data.
        json_file (str): The path where the output JSON file will be saved.
    """
    try:
        # Read the CSV file into a pandas DataFrame
        df = pd.read_csv(csv_file)

        if df.empty:
            print("The input CSV file is empty. No analysis performed.")
            return

        # 1. Calculate total donation amount per country
        country_totals = df.groupby('country_code')['amount'].sum()

        # 2. Calculate the grand total of all donations
        total_donation_amount = df['amount'].sum()

        if total_donation_amount == 0:
            print("The total donation amount is zero. Cannot calculate shares.")
            shares_data = {}
        else:
            # Prepare the structure for the output JSON
            shares_data = {}

            # Iterate through each country's data to build the required dictionary structure
            for country, total_amount in country_totals.items():
                # Calculate percentage share
                share_percentage = (total_amount / total_donation_amount) * 100

                shares_data[country] = {
                    "donors": df[df['country_code'] == country].shape[0],  # Count rows for this country
                    "share": round(share_percentage, 2)               # Round the share to two decimals
                }

        # Write the resulting dictionary to a JSON file
        with open(json_file, 'w') as f:
            json.dump(shares_data, f, indent=4)

        print(f"Analysis complete. Results written successfully to {json_file}")

    except FileNotFoundError:
        print(f"Error: The file '{csv_file}' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred during processing: {e}")

if __name__ == "__main__":
    # Create a dummy donors.csv for testing if it doesn't exist (optional, but helpful for execution)
    try:
        pd.read_csv("donors.csv")
    except FileNotFoundError:
        print("Creating dummy donors.csv for demonstration...")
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
        print("Dummy file created.")

    # Run the analysis function
    analyze_donations()
```
