# analysis.py
import pandas as pd
import json

def analyze_participants(csv_file="participants.csv", json_file="result.json"):
    """
    Reads participant data from a CSV file and aggregates statistics by country code 
    and postcode area, saving the result to a JSON file.
    """
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"Error: {csv_file} not found.")
        return

    # Ensure amount is numeric
    df['amount'] = pd.to_numeric(df['amount'])

    # Extract the first two digits of the postcode as the area
    # Assuming postcodes are strings and at least 2 characters long for safety, 
    # though typical postal codes might need more specific handling based on country formats.
    df['postcode_area'] = df['postcode'].astype(str).str[:2]

    # Group by country_code and postcode_area
    grouped = df.groupby(['country_code', 'postcode_area']).agg(
        people=('person_id', 'count'),
        mean_amount=('amount', 'mean')
    )

    result = {}
    for (cc, pa), data in grouped.iterrows():
        if cc not in result:
            result[cc] = {}
        
        # The key for the inner dictionary is the postcode area string
        result[cc][pa] = {
            "people": int(data['people']),
            "mean_amount": round(float(data['mean_amount']), 2)
        }

    # Write the result to a JSON file
    with open(json_file, 'w') as f:
        json.dump(result, f, indent=4)
    
    print(f"Analysis complete. Results written to {json_file}")

if __name__ == '__main__':
    # Example usage (requires participants.csv to exist in the same directory)
    analyze_participants()
