# analysis.py
import pandas as pd

def analyze_participants(input_csv='participants.csv', output_json='result.json'):
    """
    Reads participants.csv, analyzes the data by country code and postcode area,
    and writes the results to result.json.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Ensure necessary columns are present
    required_columns = ['country_code', 'postcode', 'amount']
    if not all(col in df.columns for col in required_columns):
        print("Error: participants.csv must contain country_code, postcode, and amount columns.")
        return

    # Extract the first two digits of the postcode as the postcode area
    df['postcode_area'] = df['postcode'].astype(str).str[:2]

    results = {}

    for country_code, group in df.groupby('country_code'):
        country_data = {}
        for postcode_area, postgroup in group.groupby('postcode_area'):
            people_count = len(postgroup)
            mean_amount = postgroup['amount'].mean()

            country_data[postcode_area] = {
                "people": people_count,
                "mean_amount": mean_amount
            }
        results[country_code] = country_data

    import json
    with open(output_json, 'w') as f:
        json.dump(results, f, indent=4)

if __name__ == '__main__':
    # Assuming participants.csv is in the same directory for execution
    analyze_participants()
