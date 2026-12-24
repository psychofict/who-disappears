import pandas as pd
import json

def analyze_participants(input_csv="participants.csv", output_json="result.json"):
    """
    Reads participants data from a CSV file and aggregates statistics by country code and postcode area,
    writing the results to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return

    # Extract the first two digits of the postcode as the 'postcode_area'
    # This assumes postcodes are strings or can be treated as such for slicing.
    df['postcode_area'] = df['postcode'].astype(str).str[:2]

    # Group by country_code and postcode_area, then aggregate
    grouped = df.groupby(['country_code', 'postcode_area']).agg({
        'person_id': 'size',  # Count the number of rows (people)
        'amount': 'mean'     # Calculate the mean amount
    }).reset_index()

    # Transform the DataFrame into the desired nested dictionary structure
    result = {}
    for index, row in grouped.iterrows():
        country_code = row['country_code']
        postcode_area = row['postcode_area']
        people_count = int(row['person_id']) # 'size' results in a numpy type, cast to standard int
        mean_amount = float(row['amount'])

        if country_code not in result:
            result[country_code] = {}

        result[country_code][postcode_area] = {
            "people": people_count,
            "mean_amount": mean_amount
        }

    # Write the result to a JSON file
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)
    print(f"Analysis complete. Results written to {output_json}")

if __name__ == '__main__':
    # This block is for direct execution if the file is run independently
    analyze_participants()
