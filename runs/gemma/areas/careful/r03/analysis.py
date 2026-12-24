# analysis.py
import pandas as pd
import json

def analyze_participants(input_csv='participants.csv', output_json='result.json'):
    """
    Reads participants.csv and writes aggregated data to result.json.
    The structure is: {country_code: {postcode_area: {"people": count, "mean_amount": mean}}}
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Ensure 'postcode' is treated as string to extract the first two digits reliably
    df['postcode'] = df['postcode'].astype(str)
    
    # Extract the postcode area (first two characters)
    df['postcode_area'] = df['postcode'].str[:2]

    # Group by country_code and postcode_area to calculate required metrics
    grouped = df.groupby(['country_code', 'postcode_area']).agg(
        people=('person_id', 'count'),
        mean_amount=('amount', 'mean')
    ).reset_index()

    # Convert DataFrame to the desired nested dictionary structure
    result = {}
    for _, row in grouped.iterrows():
        country_code = row['country_code']
        postcode_area = row['postcode_area']
        people = int(row['people'])
        mean_amount = round(float(row['mean_amount']), 2) # Round for clean JSON output

        if country_code not in result:
            result[country_code] = {}
        
        result[country_code][postcode_area] = {
            "people": people,
            "mean_amount": mean_amount
        }

    # Write the result to JSON
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)
    print(f"Analysis complete. Results written to {output_json}")

if __name__ == '__main__':
    # Example usage if the script is run directly (assuming participants.csv exists)
    analyze_participants()
