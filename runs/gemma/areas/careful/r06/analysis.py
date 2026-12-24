import pandas as pd
import json

def analyze_participants(input_file="participants.csv", output_file="result.json"):
    """
    Reads participants data from CSV, aggregates it by country code and postcode area,
    and writes the result to a JSON file.
    """
    try:
        df = pd.read_csv(input_file)
    except FileNotFoundError:
        print(f"Error: Input file {input_file} not found.")
        return

    # Extract postcode area (first two digits)
    # Assuming postcodes are strings or can be safely converted to string for slicing
    df['postcode_area'] = df['postcode'].astype(str).str[:2]

    results = {}

    for country_code, group in df.groupby('country_code'):
        results[country_code] = {}
        for postcode_area, sub_group in group.groupby('postcode_area'):
            count = len(sub_group)
            mean_amount = sub_group['amount'].mean()

            results[country_code][postcode_area] = {
                "people": count,
                "mean_amount": round(float(mean_amount), 2) # Rounding for consistent JSON output
            }

    with open(output_file, 'w') as f:
        json.dump(results, f, indent=4)

if __name__ == '__main__':
    analyze_participants()
