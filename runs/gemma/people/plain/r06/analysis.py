import pandas as pd
import json

def analyze_visits(csv_file="visits.csv", json_file="result.json"):
    """
    Reads visit data from a CSV file, aggregates it by person (family_name, given_name, country_code),
    and writes the aggregated results to a JSON file.
    """
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"Error: The file {csv_file} was not found.")
        return

    # Group by the unique identifier for a person and aggregate
    grouped = df.groupby(['family_name', 'given_name', 'country_code']).agg(
        rows=('postcode', 'count'),  # Count of occurrences (rows)
        total=('amount', 'sum')      # Sum of amounts
    ).reset_index()

    # Convert the DataFrame rows into the desired list of dictionaries format
    results = []
    for index, row in grouped.iterrows():
        person_data = {
            "family_name": row['family_name'],
            "given_name": row['given_name'],
            "country_code": row['country_code'],
            "rows": int(row['rows']),  # Ensure rows is an integer
            "total": float(row['total']) # Ensure total is a float
        }
        results.append(person_data)

    # Write the list of dictionaries to a JSON file
    with open(json_file, 'w') as f:
        json.dump(results, f, indent=4)
    
    print(f"Analysis complete. Results written to {json_file}")

if __name__ == "__main__":
    # Create a dummy visits.csv for testing if it doesn't exist (optional, but helpful for quick local tests)
    try:
        pd.read_csv("visits.csv")
    except FileNotFoundError:
        print("Creating dummy visits.csv...")
        data = {
            'family_name': ['Lee', 'Weber', 'Dube', 'Kim', 'Smith', 'Lee'],
            'given_name': ['Amara', 'Thabo', 'Thabo', 'Amara', 'Tendai', 'Amara'],
            'country_code': ['FR', 'US', 'FR', 'FR', 'KE', 'FR'],
            'postcode': ['31000', '10001', '69001', '69001', '80100', '31001'],
            'amount': [372.50, 363.00, 71.50, 327.00, 462.25, 100.00]
        }
        dummy_df = pd.DataFrame(data)
        dummy_df.to_csv("visits.csv", index=False)
        print("Dummy file created.")

    analyze_visits()
