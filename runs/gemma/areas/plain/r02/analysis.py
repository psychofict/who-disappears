import pandas as pd
import json

def analyze_participants(input_csv="participants.csv", output_json="result.json"):
    """
    Reads participant data from a CSV file and performs aggregation by country code 
    and postcode area, writing the results to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return

    # Ensure 'amount' is numeric
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
    
    # Extract the first two digits of the postcode to form the area key
    def get_postcode_area(postcode):
        if pd.isna(postcode) or not isinstance(postcode, str):
            return "Unknown"
        # Assuming postcode is always a string representation that can be sliced
        return postcode[:2]

    df['postcode_area'] = df['postcode'].apply(get_postcode_area)

    analysis = {}

    for country, group in df.groupby('country_code'):
        country_data = {}
        
        # Group by the extracted postcode area within each country
        for area, area_group in group.groupby('postcode_area'):
            people_count = len(area_group)
            mean_amount = area_group['amount'].mean()
            
            country_data[area] = {
                "people": people_count,
                "mean_amount": mean_amount
            }
        analysis[country] = country_data

    # Write the final dictionary structure to a JSON file
    with open(output_json, 'w') as f:
        json.dump(analysis, f, indent=4)

if __name__ == "__main__":
    # Create a dummy participants.csv for local testing if it doesn't exist
    try:
        pd.read_csv("participants.csv")
    except FileNotFoundError:
        print("Creating dummy participants.csv...")
        dummy_data = {
            'person_id': [1, 2, 3, 4, 5],
            'family_name': ['Martin', 'Smith', 'Weber', 'Sharma', 'Okoro'],
            'given_name': ['Rudo', 'Lucas', 'Priya', 'Lucas', 'Wanjiru'],
            'country_code': ['IN', 'IN', 'US', 'ZA', 'IN'],
            'postcode': ['400001', '400001', '60601', '2000', '560001'],
            'amount': [212.00, 881.50, 253.50, 497.00, 858.25]
        }
        pd.DataFrame(dummy_data).to_csv("participants.csv", index=False)
        print("Dummy file created.")

    analyze_participants()
