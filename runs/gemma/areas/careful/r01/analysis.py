import pandas as pd
import json
from typing import Dict, Any

def analyze_participants(input_csv: str, output_json: str):
    """
    Reads participants data from a CSV, aggregates it by country and postcode area,
    calculates counts and mean amount, and writes the result to a JSON file.

    Args:
        input_csv: Path to the input CSV file.
        output_json: Path where the resulting JSON structure will be written.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file not found at {input_csv}")
        return

    # Ensure 'amount' is numeric, coercing errors to NaN if necessary
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')

    if df.empty:
        result = {}
    else:
        # Extract the first two digits of the postcode as the area identifier
        # We assume postcodes are strings and have at least 2 characters for this logic to be safe.
        df['postcode_area'] = df['postcode'].astype(str).str[:2]

        # Group by country_code and postcode_area
        grouped = df.groupby(['country_code', 'postcode_area']).agg(
            people=('person_id', 'size'),
            mean_amount=('amount', 'mean')
        )

        # Convert the grouped DataFrame to the required nested dictionary structure
        result: Dict[str, Any] = {}
        for (country, area), data in grouped.iterrows():
            if country not in result:
                result[country] = {}
            
            result[country][area] = {
                "people": int(data['people']),  # Ensure count is a standard Python integer
                "mean_amount": float(data['mean_amount']) # Ensure mean is a standard Python float
            }

    # Write the final dictionary to the output JSON file
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)

if __name__ == '__main__':
    # Example usage (assuming participants.csv exists in the same directory)
    INPUT_FILE = 'participants.csv'
    OUTPUT_FILE = 'result.json'
    analyze_participants(INPUT_FILE, OUTPUT_FILE)
