import pandas as pd
import json

def analyze_participants(input_csv: str, output_json: str):
    """
    Reads participants data from a CSV file and aggregates it into a structured JSON format.

    The structure is keyed by country_code -> postcode area (first two digits) -> 
    {"people": count, "mean_amount": mean}.

    Args:
        input_csv: Path to the input CSV file.
        output_json: Path where the resulting JSON object will be written.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        raise FileNotFoundError(f"Input file not found at {input_csv}")

    if 'postcode' not in df.columns or 'country_code' not in df.columns or 'amount' not in df.columns:
        raise ValueError("CSV must contain columns: person_id, family_name, given_name, country_code, postcode, amount")

    # Extract the first two digits of the postcode to represent the area
    df['postcode_area'] = df['postcode'].astype(str).str[:2]

    # Group by country_code and postcode_area to calculate required metrics
    grouped = df.groupby(['country_code', 'postcode_area']).agg({
        'person_id': 'count',  # Count of people (ensures no record is lost)
        'amount': ['mean']     # Mean amount
    }).reset_index()

    # Restructure the DataFrame into the required nested dictionary format
    result = {}
    for _, row in grouped.iterrows():
        cc = row['country_code']
        pa = row['postcode_area']
        count = int(row['person_id'])  # Count from the aggregation
        mean_amount = float(row['amount'][0]) # Mean amount

        if cc not in result:
            result[cc] = {}
        
        result[cc][pa] = {
            "people": count,
            "mean_amount": mean_amount
        }

    # Write the final structure to JSON
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)

if __name__ == '__main__':
    # Example usage: Create a dummy input file for testing if run directly
    dummy_data = """person_id,family_name,given_name,country_code,postcode,amount
1,Martin,Rudo,IN,400001,212.00
2,Smith,Lucas,IN,400001,881.50
3,Weber,Priya,US,60601,253.50
4,Sharma,Lucas,ZA,2000,497.00
5,Okoro,Wanjiru,IN,560001,858.25"""
    with open("participants.csv", "w") as f:
        f.write(dummy_data)
    
    analyze_participants("participants.csv", "result.json")

