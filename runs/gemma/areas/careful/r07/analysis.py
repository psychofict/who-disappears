import pandas as pd

def analyze_participants(input_csv="participants.csv", output_json="result.json"):
    """
    Reads participants data from a CSV, aggregates it by country code and postcode area,
    calculates the count and mean amount for each group, and writes the results to a JSON file.

    Args:
        input_csv (str): Path to the input CSV file.
        output_json (str): Path where the resulting JSON object will be saved.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file {input_csv} not found.")
        return

    # Ensure 'amount' is numeric, coercing errors to NaN if necessary for robust calculation
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')

    # Extract the postcode area (first two digits)
    def get_postcode_area(postcode):
        if pd.isna(postcode) or not isinstance(postcode, str) or len(str(postcode)) < 2:
            return "Unknown"  # Handle invalid/short postcodes gracefully
        return str(postcode)[:2]

    df['postcode_area'] = df['postcode'].apply(get_postcode_area)

    # Group by country_code and postcode_area to calculate required metrics
    grouped = df.groupby(['country_code', 'postcode_area']).agg(
        people=('person_id', 'size'),  # Count of rows in the group
        mean_amount=('amount', 'mean') # Mean of the amount for the group
    ).reset_index()

    # Convert DataFrame to the required nested dictionary structure
    result = {}
    for index, row in grouped.iterrows():
        country_code = row['country_code']
        postcode_area = row['postcode_area']
        people = int(row['people'])
        mean_amount = float(row['mean_amount'])

        if country_code not in result:
            result[country_code] = {}

        result[country_code][postcode_area] = {
            "people": people,
            "mean_amount": mean_amount
        }

    # Write the final structure to a JSON file
    with open(output_json, 'w') as f:
        import json
        json.dump(result, f, indent=4)

if __name__ == '__main__':
    analyze_participants()
