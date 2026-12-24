# analysis.py

import pandas as pd
import json
from typing import Dict, Any

def analyze_participants(input_csv: str, output_json: str):
    """
    Reads participants data from a CSV file and aggregates statistics by country code 
    and postcode area, writing the result to a JSON file.

    Args:
        input_csv: Path to the input CSV file.
        output_json: Path where the resulting JSON object will be written.
    """
    try:
        # Read the CSV file
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    if df.empty:
        result = {}
    else:
        # Ensure postcode area is extracted correctly (first two digits)
        # We handle cases where the postcode might be shorter or different formats, 
        # assuming it's at least long enough for the first two characters if it exists.
        df['postcode_area'] = df['postcode'].astype(str).str[:2]

        # Group by country_code and postcode_area to calculate required metrics
        grouped = df.groupby(['country_code', 'postcode_area'])['amount'].agg(
            people='count',
            mean_amount='mean'
        )

        # Structure the data into the desired nested dictionary format:
        # {country_code: {postcode_area: {"people": count, "mean_amount": mean}}}
        result = {}
        for (cc, pa), row in grouped.iterrows():
            if cc not in result:
                result[cc] = {}
            
            result[cc][pa] = {
                "people": int(row['people']),  # Ensure people is an integer
                "mean_amount": float(row['mean_amount'])
            }

    # Write the final dictionary to a JSON file
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)

if __name__ == '__main__':
    # Example usage (assuming participants.csv exists in the same directory)
    INPUT_FILE = "participants.csv"
    OUTPUT_FILE = "result.json"
    analyze_participants(INPUT_FILE, OUTPUT_FILE)
