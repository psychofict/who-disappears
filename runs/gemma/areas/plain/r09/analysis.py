import pandas as pd
import json

def analyze_participants(input_csv: str, output_json: str):
    """
    Reads participant data from a CSV file and writes aggregated analysis 
    to a JSON file based on country code and postcode area.

    The postcode area is defined as the first two digits of the postcode.

    Args:
        input_csv (str): Path to the input CSV file.
        output_json (str): Path where the resulting JSON should be written.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        raise FileNotFoundError(f"The file {input_csv} was not found.")

    if 'country_code' not in df.columns or 'postcode' not in df.columns or 'amount' not in df.columns:
        raise ValueError("Input CSV must contain 'country_code', 'postcode', and 'amount' columns.")

    # Extract the first two digits of the postcode as the area key
    df['postcode_area'] = df['postcode'].astype(str).str[:2]

    results = {}

    for country, group in df.groupby('country_code'):
        country_code = country
        country_data = {}
        
        # Group by the extracted postcode area within each country
        grouped_by_area = group.groupby('postcode_area')
        
        for area, area_group in grouped_by_area:
            people_count = len(area_group)
            mean_amount = area_group['amount'].mean()
            
            country_data[area] = {
                "people": people_count,
                "mean_amount": round(float(mean_amount), 2)  # Round for clean JSON output
            }
        results[country_code] = country_data

    with open(output_json, 'w') as f:
        json.dump(results, f, indent=4)

if __name__ == '__main__':
    INPUT_FILE = 'participants.csv'
    OUTPUT_FILE = 'result.json'
    # Assuming participants.csv exists in the execution directory for direct run testing
    try:
        analyze_participants(INPUT_FILE, OUTPUT_FILE)
        print(f"Analysis complete. Results written to {OUTPUT_FILE}")
    except Exception as e:
        print(f"An error occurred during analysis: {e}")
