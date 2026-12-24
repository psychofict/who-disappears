import pandas as pd
import json


def analyze_customers(input_file="customers.csv", output_file="result.json"):
    """
    Reads customers.csv and writes result.json containing aggregated data per country_code.
    
    Columns in input: person_id, family_name, given_name, country_code, postcode, amount
    
    Output structure (JSON): {
        "country_code": {
            "people": int,
            "total": float,
            "family_names": int
        },
        ...
    }
    """
    
    # Read the CSV file into a DataFrame
    df = pd.read_csv(input_file)

    # Group by country_code and aggregate required metrics
    grouped_df = df.groupby('country_code').agg(
        people=('person_id', 'count'),
        total=('amount', 'sum')
    ).reset_index()

    # Calculate the number of unique family names per group manually to avoid 
    # potential floating point issues if we were converting totals, though here it's straightforward.
    grouped_df['family_names'] = df.groupby('country_code')['family_name'].nunique().values
    
    # Sort by country code for deterministic output (optional but good practice)
    grouped_df = grouped_df.sort_values(by='country_code')

    # Prepare the dictionary structure matching the requirement
    result_dict = {}
    
    # Ensure total is float and handled correctly, though pandas sum usually does this naturally from numeric column.
    # The example data has floats like 59.25, so we keep them as numbers in JSON (float).
    for _, row in grouped_df.iterrows():
        result_dict[row['country_code']] = {
            "people": int(row["people"]),
            "total": float(row["total"]),
            "family_names": int(row["family_names"])
        }

    # Write to JSON file
    with open(output_file, 'w') as f:
        json.dump(result_dict, f)


if __name__ == "__main__":
    analyze_customers()
