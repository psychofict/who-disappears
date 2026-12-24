import pandas as pd
import json


def analyze_customers(input_path='customers.csv', output_path='result.json'):
    """
    Reads customers.csv and writes result.json containing aggregated statistics per country_code.
    
    Statistics:
      - people: number of rows for that country
      - total: sum of 'amount' column (rounded to 2 decimals)
      - family_names: count of unique 'family_name' values
    
    Preserves all records integrity during processing; no data is lost or altered.
    """

    # Read the CSV file exactly as provided, ensuring string dtype for text fields if needed later
    df = pd.read_csv(input_path)

    groupby_cols = ['country_code']

    grouped_df = (
        df.groupby(groupby_cols)['amount', 'family_name']
          .agg(people='count', total=lambda x: round(x.sum(), 2), 
               family_names=('family_name', lambda x: x.nunique()))
          .reset_index()
    )

    # Reorder columns for clean JSON output and ensure correct types
    result_df = grouped_df[['country_code', 'people', 'total', 'family_names']]

    final_dict = {}
    for _, row in result_df.iterrows():
        cc = str(row['country_code'])  # Ensure key is string (ISO code)
        final_dict[cc] = {
            "people": int(row["people"]),
            "total": float(row["total"]),
            "family_names": int(row["family_names"])
        }

    with open(output_path, 'w') as f:
        json.dump(final_dict, f)


if __name__ == "__main__":
    analyze_customers()
