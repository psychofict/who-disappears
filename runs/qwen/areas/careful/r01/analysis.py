import json
import pandas as pd


def compute_stats(input_file='participants.csv'):
    """Reads participants.csv and aggregates data by country_code and postcode area."""
    df = pd.read_csv(input_file)
    
    # Group by country_code and the first two digits of postcode (postcode_area)
    grouped = df.groupby(['country_code', df['postcode'].astype(str).str[:2]])\
                .agg(people=('person_id', 'count'), mean_amount=('amount', 'mean'))\
                .reset_index()

    # Reorder columns to match expected output structure if necessary, though dict conversion handles this naturally.
    result_dict = grouped.to_dict(orient='records')
    
    final_output = {}
    for record in result_dict:
        country_code = record['country_code']
        postcode_area = record['postcode_area']
        
        # Ensure we initialize the structure correctly
        if country_code not in final_output:
            final_output[country_code] = {}
            
        key_postcode = f"{postcode_area}"
        if key_postcode not in final_output[country_code]:
            final_output[country_code][key_postcode] = {
                "people": record['people'], 
                "mean_amount": round(record['mean_amount'], 2) # Rounding to match input precision style usually expected, though strict float is also fine.
            }

    return final_output


def write_result(output_data):
    """Writes the result dictionary to result.json."""
    with open('result.json', 'w') as f:
        json.dump(output_data, f)


if __name__ == "__main__":
    stats = compute_stats()
    write_result(stats)
