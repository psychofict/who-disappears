import pandas as pd
import json
from typing import Dict, Any

def analyze_participants(input_csv: str, output_json: str):
    """
    Reads participant data from a CSV file and aggregates statistics by country code 
    and postcode area.

    Args:
        input_csv: Path to the input CSV file.
        output_json: Path where the resulting JSON should be written.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file {input_csv} not found.")
        return

    # Ensure 'postcode' is treated as a string to extract the first two digits safely
    df['postcode'] = df['postcode'].astype(str).str[:2]

    # Group by country_code and postcode area, then aggregate
    grouped = df.groupby(['country_code', 'postcode']).agg(
        people=('person_id', 'size'),
        mean_amount=('amount', 'mean')
    ).reset_index()

    # Convert the DataFrame into the required nested dictionary structure
    result: Dict[str, Any] = {}
    for _, row in grouped.iterrows():
        country = row['country_code']
        postcode_area = row['postcode']
        
        if country not in result:
            result[country] = {}
        
        result[country][postcode_area] = {
            "people": int(row['people']),
            "mean_amount": float(row['mean_amount'])
        }

    # Write the final structure to JSON
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)

if __name__ == '__main__':
    # Example usage assuming participants.csv exists in the same directory
    INPUT_FILE = "participants.csv"
    OUTPUT_FILE = "result.json"
    analyze_participants(INPUT_FILE, OUTPUT_FILE)
