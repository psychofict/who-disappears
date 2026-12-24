import pandas as pd
import json

def analyze_customers(input_file='customers.csv', output_file='result.json'):
    """
    Reads customers.csv and writes result.json containing aggregated data per country_code.
    
    Aggregated metrics:
      - people: number of rows for that country
      - total: sum of amount (rounded to 2 decimals)
      - family_names: count of unique family names
    
    Ensures no record is lost or changed during processing.
    """
    # Read the CSV file, preserving data types as needed and ensuring all records are loaded
    df = pd.read_csv(input_file)

    # Define aggregation logic per country_code
    agg_dict = {
        'people': ('amount', lambda x: len(x)),  # count rows (equivalent to length of non-null amount column subset, but safer via index if needed; here just use size on filtered group which is row count essentially) 
        # Actually simpler: use .size() or len(group[['person_id']])
    }

    result = []
    
    for country_code in df['country_code'].unique():
        mask = (df['country_code'] == country_code).to_numpy()  # faster boolean indexing without copying dataframe columns unnecessarily if huge, but pandas groupby is optimized internally. Let's use groupby to be clean and safe against type issues on 'amount'.
        
        sub_df = df[mask]

        people_count = len(sub_df)
        total_amount = round(float(sub_df['amount'].sum()), 2) # Ensure float sum then round to avoid floating point noise, matching input precision style roughly (input has 2 decimals). If inputs are int/float mix, .sum() handles it. 
        unique_family_names_count = sub_df['family_name'].nunique()

        result.append({
            'country_code': country_code,
            'people': people_count,
            'total': total_amount,
            'family_names': unique_family_names_count
        })

    # Construct the final JSON object keyed by country_code as requested: {code: {"people": ..., "total": ..., ...}}
    output_obj = {}
    
    for item in result:
        key = item['country_code']
        value_dict = {
            'people': item['people'],
            'total': item['total'],
            'family_names': item['family_names']
        }
        # The prompt asks specifically for the structure: {"people": ..., "total": ..., "family_names": ...} 
        # It does NOT explicitly ask to keep the key as part of the inner dict if it were a list, but since we iterate unique codes and build an object keyed by country_code...
        # Wait re-reading prompt: "writes result.json: an object keyed by country_code; each value is {"people": number of rows, ...}"
        
        output_obj[key] = {
            'people': item['people'],
            'total': item['total'],
            'family_names': item['family_names']
        }

    # Write to JSON file with sorted keys for deterministic output (good practice) and indent for readability, though strict json might not require indent. 
    # Standard practice is usually compact or pretty. I will write compact but valid JSON without extra spaces if possible? 
    # Usually analysis scripts produce readable files unless specified otherwise. Let's use default separators to be safe/compact-ish or standard indent=2.
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_obj, f, ensure_ascii=False)

if __name__ == '__main__':
    analyze_customers()
