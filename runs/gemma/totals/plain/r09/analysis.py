import pandas as pd
import json

def analyze_customers(input_csv: str, output_json: str):
    """
    Reads customer data from a CSV file, performs aggregation by country_code,
    and writes the results to a JSON file.

    Args:
        input_csv (str): Path to the input customers.csv file.
        output_json (str): Path where the result.json should be written.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        raise FileNotFoundError(f"Input file not found at {input_csv}")

    if 'country_code' not in df.columns or 'amount' not in df.columns or 'family_name' not in df.columns:
        raise ValueError("CSV must contain 'country_code', 'amount', and 'family_name' columns.")

    # Group by country_code and calculate required metrics
    analysis = df.groupby('country_code').agg(
        people=('person_id', 'size'),  # Count of rows (number of people)
        total=('amount', 'sum'),      # Sum of amount
        family_names=('family_name', 'nunique') # Number of unique family names
    ).reset_index()

    # Convert the DataFrame to the required JSON structure
    result = {}
    for index, row in analysis.iterrows():
        country_code = row['country_code']
        result[country_code] = {
            "people": int(row['people']),
            "total": float(row['total']),
            "family_names": int(row['family_names'])
        }

    # Write the result to a JSON file
    with open(output_json, 'w') as f:
        json.dump(result, f, indent=4)

if __name__ == '__main__':
    INPUT_FILE = 'customers.csv'
    OUTPUT_FILE = 'result.json'

    # Create a dummy customers.csv for testing if it doesn't exist (for direct execution)
    try:
        with open(INPUT_FILE, 'r') as f:
            pass
    except FileNotFoundError:
        print(f"Creating dummy {INPUT_FILE}...")
        dummy_data = """person_id,family_name,given_name,country_code,postcode,amount
1,Weber,Priya,ZA,6001,59.25
2,Ncube,John,ZA,2000,507.25
3,Lee,Rudo,ZA,8001,271.00
4,Müller,Rudo,FR,13001,206.50
5,Moyo,Claire,KE,40100,442.00"""
        with open(INPUT_FILE, 'w') as f:
            f.write(dummy_data)

    try:
        analyze_customers(INPUT_FILE, OUTPUT_FILE)
        print(f"Analysis complete. Results written to {OUTPUT_FILE}")
    except Exception as e:
        print(f"An error occurred during analysis: {e}")
