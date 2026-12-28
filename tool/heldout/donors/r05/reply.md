```python
import pandas as pd

def analyze_donors(csv_file="donors.csv", json_file="shares.json"):
    """
    Reads donor data from a CSV, calculates the percentage share of total donations 
    for each country, and writes the results to a JSON file.
    """
    try:
        # Read the CSV file
        df = pd.read_csv(csv_file)

        if df.empty:
            print("Warning: The input file is empty.")
            return

        # 1. Calculate total amount per country
        country_summary = df.groupby('country_code').agg({
            'amount': 'sum',
            'donor_id': 'count'  # Count the number of donors in each country
        }).reset_index()

        # Rename columns for clarity in the final output structure
        country_summary.rename(columns={
            'amount': 'total_amount',
            'donor_id': 'donors'
        }, inplace=True)

        # 2. Calculate the total amount donated across all countries
        total_donation = country_summary['total_amount'].sum()

        if total_donation == 0:
            print("Warning: Total donation amount is zero, cannot calculate shares.")
            shares_data = {}
        else:
            # 3. Calculate the percentage share for each country
            country_summary['share'] = (country_summary['total_amount'] / total_donation) * 100

            # Format the data into the desired dictionary structure
            shares_data = {}
            for index, row in country_summary.iterrows():
                country_code = row['country_code']
                shares_data[country_code] = {
                    "donors": int(row['donors']),  # Ensure donors count is an integer
                    "share": round(float(row['share']), 2) # Round share to two decimals
                }

        # Write the resulting dictionary to a JSON file
        with open(json_file, 'w') as f:
            import json
            json.dump(shares_data, f, indent=4)

        print(f"Successfully analyzed donors and wrote results to {json_file}")

    except FileNotFoundError:
        print(f"Error: The file '{csv_file}' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    # --- Setup for testing (Create a dummy donors.csv if it doesn't exist) ---
    try:
        with open("donors.csv", "x") as f:
            f.write("donor_id,family_name,given_name,country_code,postcode,amount\n")
            f.write("1,Banda,Tariq,EG,11511,69.00\n")
            f.write("2,Costa,Giulia,EG,21500,113.00\n")
            f.write("3,Banda,Linh,ZM,50100,262.75\n")
            f.write("4,Ivanova,Tariq,EG,11511,140.20\n")
            f.write("5,Costa,Omar,CZ,11000,198.20\n")
    except FileExistsError:
        pass # File already exists, proceed with analysis

    # Run the analysis
    analyze_donors()
```
