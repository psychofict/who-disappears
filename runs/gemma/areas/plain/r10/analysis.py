import pandas as pd
import json

def analyze_participants(input_csv="participants.csv", output_json="result.json"):
    """
    Reads participant data from a CSV file and performs aggregation by country code 
    and postcode area, saving the result to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return

    # Ensure 'postcode' is treated as string for slicing
    df['postcode'] = df['postcode'].astype(str)
    
    # Extract the first two digits of the postcode to represent the area
    # Handle cases where postcode might be shorter than 2 characters, though unlikely with ISO standards
    df['area'] = df['postcode'].apply(lambda x: str(x)[:2])

    # Group by country_code and area, then aggregate
    grouped = df.groupby(['country_code', 'area']).agg(
        people=('person_id', 'size'),
        mean_amount=('amount', 'mean')
    ).reset_index()

    # Convert the DataFrame into the required nested dictionary structure
    result = {}
    for _, row in grouped.iterrows():
        country = row['country_code']
        area = row['area']
        data = {
            "people": int(row['people']),
            "mean_amount": round(float(row['mean_amount']), 2) # Rounding for clean JSON output
        }

        if country not in result:
            result[country] = {}
        
        result[country][area] = data

    # Write the final structure to a JSON file
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)
    
    print(f"Analysis complete. Results written to {output_json}")

if __name__ == "__main__":
    # Example usage if run directly (assuming participants.csv exists)
    analyze_participants()
