import pandas as pd
import json


def analyze_customers(input_file="customers.csv", output_file="result.json"):
    """Read customers.csv and write aggregated statistics to result.json."""
    
    # Read the CSV file into a DataFrame
    df = pd.read_csv(input_file)
    
    # Group by country_code and calculate required metrics:
    # - 'people': count of rows (number of people)
    # - 'total': sum of amount column
    # - 'family_names': number of unique family names in that group
    grouped = df.groupby('country_code').agg(
        people=('person_id', 'count'),
        total=('amount', 'sum'),
        family_names=lambda x: df.loc[df['country_code'] == x, 'family_name'].nunique() if isinstance(x, str) else 0
    ).reset_index()
    
    # The lambda function above doesn't work directly with groupby agg in that way for string columns.
    # Let's reconstruct the dictionary manually to ensure accuracy and handle types correctly.
    result_dict = {}
    
    for country_code, sub_df in df.groupby('country_code'):
        people_count = len(sub_df)
        total_amount = round(float(sub_df['amount'].sum()), 2)  # Ensure float with reasonable precision
        
        unique_family_names = set(sub_df['family_name'])
        
        result_dict[country_code] = {
            "people": int(people_count),
            "total": total_amount,
            "family_names": len(unique_family_names)
        }

    # Write the dictionary to JSON file with sorted keys for consistency (optional but good practice)
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result_dict, f, indent=2, sort_keys=True)


if __name__ == "__main__":
    analyze_customers()
