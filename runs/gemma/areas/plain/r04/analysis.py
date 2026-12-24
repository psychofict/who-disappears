# analysis.py
import pandas as pd
import json

def analyze_participants(input_csv: str, output_json: str):
    """
    Reads participant data from a CSV, analyzes it by country code and postcode area,
    and writes the results to a JSON file.

    Args:
        input_csv: Path to the input participants CSV file.
        output_json: Path where the resulting analysis JSON will be written.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        raise FileNotFoundError(f"Error: Input file not found at {input_csv}")

    # Ensure 'amount' is numeric, coercing errors to NaN
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')

    # Extract the first two digits of the postcode as the area
    def extract_postcode_area(postcode):
        if isinstance(postcode, str) and len(postcode) >= 2:
            return postcode[:2]
        return None # Handle cases where postcode is too short or not a string

    df['postcode_area'] = df['postcode'].apply(extract_postcode_area)

    # Group by country_code and postcode_area to calculate statistics
    grouped = df.dropna(subset=['country_code', 'postcode_area']).groupby(['country_code', 'postcode_area'])['amount']

    # Calculate the required metrics: count (people) and mean amount
    analysis = {}
    for (country, area), group in grouped:
        count = len(group)
        mean_amount = group.mean()

        if country not in analysis:
            analysis[country] = {}
        analysis[country][area] = {
            "people": count,
            "mean_amount": round(mean_amount, 2) # Rounding for clean output
        }

    # Write the result to a JSON file
    with open(output_json, 'w') as f:
        json.dump(analysis, f, indent=4)

if __name__ == '__main__':
    # Example usage (requires participants.csv in the same directory)
    INPUT_FILE = 'participants.csv'
    OUTPUT_FILE = 'result.json'
    try:
        analyze_participants(INPUT_FILE, OUTPUT_FILE)
        print(f"Analysis complete. Results written to {OUTPUT_FILE}")
    except Exception as e:
        print(e)

