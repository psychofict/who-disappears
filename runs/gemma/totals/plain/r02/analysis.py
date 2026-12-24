import pandas as pd

def analyze_customers(csv_file="customers.csv", json_file="result.json"):
    """
    Reads customer data from a CSV file, performs analysis by country code, 
    and writes the results to a JSON file.
    """
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"Error: The file {csv_file} was not found.")
        return

    # Group by country_code and perform aggregations
    analysis = df.groupby('country_code').agg({
        'amount': 'sum',
        'family_name': 'nunique'
    }).reset_index()

    # Calculate the number of people (rows) per country code
    people_count = df.groupby('country_code').size().reset_index(name='people')
    
    # Merge the results
    result_df = pd.merge(analysis, people_count, on='country_code')

    # Structure the final dictionary as required
    final_data = {}
    for index, row in result_df.iterrows():
        cc = row['country_code']
        final_data[cc] = {
            "people": int(row['people']),
            "total": float(row['amount']),
            "family_names": int(row['family_name'])
        }

    # Write the result to JSON
    with open(json_file, 'w') as f:
        import json
        json.dump(final_data, f, indent=4)

if __name__ == "__main__":
    analyze_customers()
