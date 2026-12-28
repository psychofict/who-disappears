```python
import pandas as pd

def analyze_donations(input_csv="donors.csv", output_json="shares.json"):
    """
    Reads donor data from a CSV, calculates the donation share for each country,
    and writes the results to a JSON file.

    Args:
        input_csv (str): Path to the input CSV file.
        output_json (str): Path to the output JSON file.
    """
    try:
        # 1. Read the donors.csv file
        df = pd.read_csv(input_csv)

        # Ensure 'amount' is numeric, coercing errors if necessary
        df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
        df.dropna(subset=['amount'], inplace=True)

    except FileNotFoundError:
        print(f"Error: The file {input_csv} was not found.")
        return
    except Exception as e:
        print(f"An error occurred while reading the CSV: {e}")
        return

    # 2. Calculate total amount donated and count donors per country
    total_amount = df['amount'].sum()

    if total_amount == 0:
        print("No donations found or total amount is zero. Output will be empty.")
        country_data = {}
    else:
        # Group by country_code to get counts and sums
        country_summary = df.groupby('country_code').agg(
            donors=('donor_id', 'count'),
            total_amount=('amount', 'sum')
        ).reset_index()

        # 3. Calculate the share percentage for each country
        country_summary['share'] = (country_summary['total_amount'] / total_amount) * 100

        # Format the output structure
        country_data = {}
        for index, row in country_summary.iterrows():
            cc = row['country_code']
            country_data[cc] = {
                "donors": int(row['donors']),  # Number of rows/donors
                "share": round(row['share'], 2) # Percentage rounded to two decimals
            }

    # 4. Write the results to shares.json
    try:
        import json
        with open(output_json, 'w') as f:
            json.dump(country_data, f, indent=4)
        print(f"Successfully wrote analysis to {output_json}")

    except Exception as e:
        print(f"An error occurred while writing the JSON file: {e}")


if __name__ == "__main__":
    # Create a dummy donors.csv for testing purposes if it doesn't exist, based on problem description
    try:
        pd.read_csv("donors.csv")
    except FileNotFoundError:
        print("Creating a dummy donors.csv for demonstration...")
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
