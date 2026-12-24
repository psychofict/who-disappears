import pandas as pd
import json


def analyze_participants(input_file='participants.csv', output_file='result.json'):
    """
    Reads participants.csv and writes result.json with aggregated data by country_code 
    and postcode area (first two digits of the postcode).
    
    Structure: {country_code: {postcode_area: {"people": count, "mean_amount": mean}}}
    """
    df = pd.read_csv(input_file)

    # Extract first two digits of postcode as 'area'
    df['area'] = df['postcode'].astype(str).str[:2]

    # Group by country_code and area
    grouped = df.groupby(['country_code', 'area'])\
                .agg(people=('amount', 'count'), mean_amount=('amount', 'mean'))\
                .reset_index()

    result_dict = {}
    
    for _, row in grouped.iterrows():
        cc = row['country_code']
        area = row['area']
        
        if cc not in result_dict:
            result_dict[cc] = {}
        
        # Format mean_amount to exactly 2 decimal places, but ensure it's a number (float)
        mean_amt = float(row['mean_amount'])
        people_count = int(row['people'])

        result_dict[cc][area] = {
            "people": people_count,
            "mean_amount": round(mean_amt, 2)
        }

    with open(output_file, 'w') as f:
        json.dump(result_dict, f, indent=4)


if __name__ == '__main__':
    analyze_participants()
