import pandas as pd
import json


def load_data(filepath):
    """Load the CSV file into a DataFrame."""
    return pd.read_csv(filepath)


def analyze_participants(df):
    """Aggregate data by country_code and postcode area (first two digits)."""
    
    # Create a new column for the first two digits of the postcode
    df['postcode_area'] = df['postcode'].str[:2]

    # Group by 'country_code' and 'postcode_area', then calculate count and mean amount
    result_dict = {}
    
    grouped_df = df.groupby(['country_code', 'postcode_area'], as_index=False).agg({
        'person_id': 'count',          # This will be the number of people
        'amount': 'mean'               # Mean of amounts
    })

    # Rename columns for clarity before converting to nested dict structure expected by tests or usage, 
    # though we can also build it directly. Let's map to the specific JSON format required.
    
    rows = grouped_df.to_dict(orient='records')
    
    result_json_obj = {}
    for row in rows:
        country_code = row['country_code']
        postcode_area = str(row['postcode_area']) # Ensure string key
        
        if country_code not in result_json_obj:
            result_json_obj[country_code] = {}

        if postcode_area not in result_json_obj[country_code]:
            result_json_obj[country_code][postcode_area] = {
                "people": int(row['person_id']), 
                "mean_amount": float(round(row['amount'], 2)) # Round to 2 decimals for consistency with input examples
            }

    return result_json_obj


def save_results(data, filepath):
    """Save the analysis results as a JSON file."""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f)


def main():
    # Read data
    df = load_data('participants.csv')

    # Analyze
    result_dict = analyze_participants(df)

    # Write output
    save_results(result_dict, 'result.json')

if __name__ == '__main__':
    main()
