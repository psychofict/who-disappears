```python
import pandas as pd

def analyze_donations(input_csv="donors.csv", output_json="shares.json"):
    """
    Reads donor data from a CSV, calculates the donation share for each country,
    and writes the results to a JSON file.

    Args:
        input_csv (str): Path to the input donors CSV file.
        output_json (str): Path where the output shares JSON will be written.
    """
    try:
        # Read the CSV file into a pandas DataFrame
        df = pd.read_csv(input_csv)

        # 1. Calculate total donations per country
        country_totals = df.groupby('country_code')['amount'].sum().reset_index()
        country_totals.rename(columns={'amount': 'total_amount'}, inplace=True)

        # 2. Calculate the grand total of all donations
        grand_total = country_totals['total_amount'].sum()

        if grand_total == 0:
            print("Warning: Total donation amount is zero or empty. Cannot calculate shares.")
            shares_data = {}
        else:
            # 3. Calculate the share percentage for each country
            country_totals['share'] = (country_totals['total_amount'] / grand_total) * 100

            # 4. Format the data into the required structure
            shares_output = {}
            for index, row in country_totals.iterrows():
                country_code = row['country_code']
                share_percentage = round(row['share'], 2)
                
                shares_output[country_code] = {
                    "donors": len(df[df['country_code'] == country_code]),
                    "share": share_percentage
                }

        # 5. Write the result to a JSON file
        with open(output_json, 'w') as f:
            import json
            json.dump(shares_output, f, indent=4)
        
        print(f"Successfully processed data and wrote results to {output_json}")

    except FileNotFoundError:
        print(f"Error: The file '{input_csv}' was not found.")
    except Exception as e:
        print(f"An error occurred during processing: {e}")

if __name__ == "__main__":
    # Create a dummy donors.csv for testing if it doesn't exist (optional, but good practice)
    try:
        pd.read_csv("donors.csv")
    except FileNotFoundError:
        print("Creating a dummy donors.csv file for demonstration...")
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

    # Run the analysis function
    analyze_donations()
```
