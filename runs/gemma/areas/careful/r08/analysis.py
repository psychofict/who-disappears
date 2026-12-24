import pandas as pd
import json

def analyze_participants(input_csv="participants.csv", output_json="result.json"):
    """
    Reads participant data from a CSV, analyzes it by country and postcode area,
    and writes the aggregated results to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return

    # Ensure 'amount' is numeric, coercing errors to NaN
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
    
    # Drop rows where amount could not be converted (if any)
    df.dropna(subset=['amount'], inplace=True)

    # Extract the first two digits of the postcode as the area key
    def extract_postcode_area(postcode):
        if pd.isna(postcode):
            return "Unknown"
        try:
            # Assuming postcodes are strings and we take the first two characters
            return str(postcode)[:2]
        except Exception:
            return "Error"

    df['postcode_area'] = df['postcode'].apply(extract_postcode_area)

    # Group by country_code and postcode_area
    grouped = df.groupby(['country_code', 'postcode_area'])

    analysis_results = {}

    for (country, area), group in grouped:
        people_count = len(group)
        mean_amount = group['amount'].mean()

        if country not in analysis_results:
            analysis_results[country] = {}
        
        analysis_results[country][area] = {
            "people": people_count,
            "mean_amount": round(mean_amount, 2) # Rounding for clean JSON output
        }

    # Write the results to JSON
    with open(output_json, 'w') as f:
        json.dump(analysis_results, f, indent=4)
    
    print(f"Analysis complete. Results written to {output_json}")

if __name__ == '__main__':
    # To run the script directly, ensure participants.csv is in the same directory
    analyze_participants()
