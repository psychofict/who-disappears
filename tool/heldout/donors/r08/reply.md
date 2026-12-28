```python
import pandas as pd

def analyze_donors(input_csv="donors.csv", output_json="shares.json"):
    """
    Reads donors.csv, calculates donation shares per country, and writes the results to shares.json.
    """
    try:
        # Read the CSV file into a pandas DataFrame
        df = pd.read_csv(input_csv)

        # 1. Calculate total amount donated across all countries
        total_amount = df['amount'].sum()

        if total_amount == 0:
            print("Warning: Total donation amount is zero. Creating empty shares file.")
            shares_data = {}
        else:
            # 2. Group by country_code and calculate the sum of amounts for each country
            country_summary = df.groupby('country_code').agg(
                donors=('donor_id', 'count'),  # Count of donors in that country
                total_amount=('amount', 'sum') # Total amount donated in that country
            ).reset_index()

            # 3. Calculate the percentage share for each country
            country_summary['share'] = (country_summary['total_amount'] / total_amount) * 100

            # 4. Format the data into the required structure
            shares_data = {}
            for index, row in country_summary.iterrows():
                country_code = row['country_code']
                shares_data[country_code] = {
                    "donors": int(row['donors']),  # Ensure donor count is an integer
                    "share": round(float(row['share']), 2) # Round share to two decimals
                }

        # Write the resulting dictionary to shares.json
        with open(output_json, 'w') as f:
            import json
            json.dump(shares_data, f, indent=4)

        print(f"Analysis complete. Results written to {output_json}")

    except FileNotFoundError:
        print(f"Error: The file '{input_csv}' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    # Create a dummy donors.csv for testing purposes if it doesn't exist
    try:
        pd.read_csv("donors.csv")
    except FileNotFoundError:
        data = """donor_id,family_name,given_name,country_code,postcode,amount
1,Banda,Tariq,EG,11511,69.00
2,Costa,Giulia,EG,21500,113.00
3,Banda,Linh,ZM,50100,262.75
4,Ivanova,Tariq,EG,11511,140.20
5,Costa,Omar,CZ,11000,198.20"""
        with open("donors.csv", "w") as f:
            f.write(data)
        print("Created dummy donors.csv for demonstration.")

    analyze_donors()
```
