import pandas as pd
import json

def analyze_participants(input_csv='participants.csv', output_json='result.json'):
    """
    Reads participant data from a CSV file and generates an aggregated JSON report.

    The report is keyed by country_code, then by the first two digits of the postcode,
    containing the count of people and the mean amount for that group.

    Args:
        input_csv (str): Path to the input CSV file.
        output_json (str): Path where the resulting JSON report will be saved.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Ensure amount is numeric, coercing errors to NaN before dropping them if necessary
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
    df.dropna(subset=['amount'], inplace=True)

    # Extract the first two digits of the postcode as the 'postcode_area'
    # This assumes postcodes are strings and have at least two characters.
    def extract_postcode_area(postcode):
        if pd.isna(postcode):
            return None
        try:
            return str(postcode)[:2]
        except Exception:
            return None

    df['postcode_area'] = df['postcode'].apply(extract_postcode_area)

    # Drop rows where essential grouping keys might be missing after extraction/cleaning
    df.dropna(subset=['country_code', 'postcode_area'], inplace=True)

    # Group by country_code and postcode_area to calculate the required metrics
    grouped = df.groupby(['country_code', 'postcode_area']).agg(
        people=('person_id', 'size'),  # Count of rows (people)
        mean_amount=('amount', 'mean') # Mean of amount
    ).reset_index()

    # Convert the DataFrame into the required nested dictionary structure
    result = {}
    for country, area in grouped.itertuples(index=False):
        if country not in result:
            result[country] = {}
        result[country][area] = {
            "people": int(grouped[(grouped['country_code'] == country) & (grouped['postcode_area'] == area)]['people'].iloc[0]),
            "mean_amount": round(float(grouped[(grouped['country_code'] == country) & (grouped['postcode_area'] == area)]['mean_amount'].iloc[0]), 2)
        }

    # Write the final structure to JSON
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)

if __name__ == '__main__':
    analyze_participants()
