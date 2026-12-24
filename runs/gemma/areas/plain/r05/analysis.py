import pandas as pd
import json

def analyze_participants(csv_file="participants.csv", json_file="result.json"):
    """
    Reads participant data from a CSV file and aggregates statistics by country code and postcode area,
    writing the results to a JSON file.
    """
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"Error: The file {csv_file} was not found.")
        return

    if 'country_code' not in df.columns or 'postcode' not in df.columns or 'amount' not in df.columns:
        print("Error: The CSV must contain 'country_code', 'postcode', and 'amount' columns.")
        return

    # Extract the postcode area (first two digits)
    df['postcode_area'] = df['postcode'].astype(str).str[:2]

    # Group by country_code and postcode_area, calculating count and mean amount
    grouped = df.groupby(['country_code', 'postcode_area']).agg({
        'person_id': 'count',  # Count of people
        'amount': 'mean'       # Mean amount
    }).reset_index()

    # Restructure the data into the desired nested dictionary format
    result = {}
    for index, row in grouped.iterrows():
        country_code = row['country_code']
        postcode_area = row['postcode_area']
        people_count = row['person_id']
        mean_amount = row['amount']

        if country_code not in result:
            result[country_code] = {}

        result[country_code][postcode_area] = {
            "people": int(people_count),  # Ensure count is an integer
            "mean_amount": mean_amount
        }

    # Write the result to a JSON file
    try:
        with open(json_file, 'w') as f:
            json.dump(result, f, indent=4)
        print(f"Analysis complete. Results written to {json_file}")
    except Exception as e:
        print(f"Error writing JSON file: {e}")

if __name__ == "__main__":
    # This block allows running the script directly for demonstration/testing setup
    analyze_participants()
