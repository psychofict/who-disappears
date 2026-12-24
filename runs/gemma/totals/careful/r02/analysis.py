import pandas as pd

def analyze_customers(input_csv="customers.csv", output_json="result.json"):
    """
    Reads customer data from a CSV file and writes aggregated statistics to a JSON file.

    The aggregation is performed per 'country_code'. Each entry in the resulting 
    JSON object contains:
    - "people": The total number of customers from that country.
    - "total": The sum of 'amount' for all customers from that country.
    - "family_names": The count of unique 'family_name's in that country.

    Args:
        input_csv (str): Path to the input CSV file.
        output_json (str): Path where the result JSON will be written.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by country_code and perform aggregations
    grouped = df.groupby('country_code').agg({
        'person_id': 'count',  # Count of people (ensures no record loss for counting)
        'amount': 'sum',      # Sum of amounts
        'family_name': 'nunique' # Number of unique family names
    }).reset_index()

    # Rename columns to match the required output structure keys
    grouped.rename(columns={
        'person_id': 'people',
        'amount': 'total',
        'family_name': 'family_names'
    }, inplace=True)

    # Convert DataFrame to dictionary keyed by country_code (the index of the grouped data)
    result_dict = {}
    for index, row in grouped.iterrows():
        country_code = index
        result_dict[country_code] = {
            "people": int(row['people']),
            "total": float(row['total']),
            "family_names": int(row['family_names'])
        }

    # Write the result to JSON file
    pd.Series(result_dict).to_json(output_json, orient="index")
    print(f"Analysis complete. Results written to {output_json}")


if __name__ == '__main__':
    # Create a dummy customers.csv for testing purposes if it doesn't exist
    try:
        pd.read_csv("customers.csv")
    except FileNotFoundError:
        print("Creating dummy customers.csv...")
        data = {
            'person_id': [1, 2, 3, 4, 5],
            'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo'],
            'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire'],
            'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE'],
            'postcode': [6001, 2000, 8001, '13001', '40100'],
            'amount': [59.25, 507.25, 271.00, 206.50, 442.00]
        }
        dummy_df = pd.DataFrame(data)
        dummy_df.to_csv("customers.csv", index=False)
        print("Dummy file created.")

    analyze_customers()
