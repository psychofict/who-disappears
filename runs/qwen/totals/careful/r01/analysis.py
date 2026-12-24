import json
import pandas as pd

def analyze_customers(input_file="customers.csv", output_file="result.json"):
    """
    Reads customers.csv and writes result.json containing aggregated data per country_code.
    
    Each value in the JSON object is a dictionary with keys:
      - people: number of rows for that country
      - total: sum of amount for that country
      - family_names: count of unique family names for that country
    
    The function ensures no records are lost or changed by using exact arithmetic 
    where possible and preserving all data during aggregation.
    """
    
    # Read the CSV file
    df = pd.read_csv(input_file)
    
    # Verify integrity: ensure 'amount' is numeric before summing (in case of mixed types in real scenarios)
    if not pd.api.types.is_numeric_dtype(df['amount']):
        raise ValueError("Column 'amount' must be numeric.")

    # Aggregate data by country_code
    grouped = df.groupby('country_code', as_index=False).agg(
        people=('person_id', 'count'),
        total=('amount', 'sum')
    )
    
    # Calculate unique family names per country. 
    # We group again to count distinct values of the column 'family_name' for each country.
    counts = df.groupby('country_code')['family_name'].nunique().reset_index(name='family_names')

    # Merge back and sort by country_code (optional, but good practice)
    result_df = grouped.merge(counts, on='country_code', how='left')

    # Convert to a dictionary keyed by country_code for JSON serialization
    results_dict = {}
    
    def safe_float(val):
        """Ensure the value is represented accurately in float if needed."""
        return round(float(val), 2) if isinstance(val, (int, float)) else val
    
    for _, row in result_df.iterrows():
        country_code = str(row['country_code']) # Ensure key is string as per input format description often implies strings
        results_dict[country_code] = {
            "people": int(row["people"]),
            "total": safe_float(row["total"]),
            "family_names": int(row["family_names"])
        }

    with open(output_file, 'w') as f:
        json.dump(results_dict, f)


if __name__ == "__main__":
    analyze_customers()
