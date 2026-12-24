import pandas as pd
import json

def analyze_participants(input_csv='participants.csv', output_json='result.json'):
    """
    Reads participants.csv, aggregates data by country code and postcode area, 
    and writes the result to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return

    # Ensure 'amount' is numeric
    df['amount'] = pd.to_numeric(df['amount'])

    # Extract postcode area (first two digits)
    def extract_postcode_area(postcode):
        if isinstance(postcode, str) and len(postcode) >= 2:
            return postcode[:2]
        return 'Unknown' # Handle cases where postcode might be too short or not a string

    df['postcode_area'] = df['postcode'].apply(extract_postcode_area)

    # Group by country_code and postcode_area
    grouped = df.groupby(['country_code', 'postcode_area']).agg(
        people=('person_id', 'count'),  # Count the number of records (people)
        mean_amount=('amount', 'mean') # Calculate the mean amount
    ).reset_index()

    # Transform DataFrame into the required nested dictionary structure
    result = {}
    for _, row in grouped.iterrows():
        country_code = row['country_code']
        postcode_area = row['postcode_area']
        
        if country_code not in result:
            result[country_code] = {}
        
        result[country_code][postcode_area] = {
            "people": int(row['people']), # Ensure count is integer
            "mean_amount": round(float(row['mean_amount']), 2) # Round for clean JSON output, though the requirement doesn't strictly specify rounding, it's good practice.
        }

    # Write to JSON file
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)

if __name__ == '__main__':
    analyze_participants()
