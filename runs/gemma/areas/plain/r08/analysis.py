import pandas as pd
import json

def analyze_participants(input_csv='participants.csv', output_json='result.json'):
    """
    Reads participant data from a CSV, performs aggregation by country and postcode area,
    and writes the results to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return

    # Ensure 'amount' is numeric
    df['amount'] = pd.to_numeric(df['amount'])

    # Extract the postcode area (first two digits)
    # Assuming postcodes are strings or can be treated as such for slicing
    df['postcode_area'] = df['postcode'].astype(str).str[:2]

    results = {}

    for country, group in df.groupby('country_code'):
        country_data = {}
        for area, sub_group in group.groupby('postcode_area'):
            people_count = len(sub_group)
            mean_amount = sub_group['amount'].mean()

            country_data[area] = {
                "people": people_count,
                "mean_amount": round(mean_amount, 2)
            }
        results[country] = country_data

    # Write the results to a JSON file
    with open(output_json, 'w') as f:
        json.dump(results, f, indent=4)

if __name__ == '__main__':
    analyze_participants()
