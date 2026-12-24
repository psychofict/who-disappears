# analysis.py
import pandas as pd

def analyze_visits(input_csv="visits.csv", output_json="result.json"):
    """
    Reads visits.csv, aggregates data by person (family_name, given_name, country_code),
    and writes the results to result.json.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by the identifying columns and aggregate
    analysis_df = df.groupby(['family_name', 'given_name', 'country_code']).agg({
        'postcode': 'first',  # Keeping one postcode as an example, though not strictly required by output spec
        'amount': 'sum'      # Summing the amounts
    }).reset_index()

    # Count the number of rows for each person (group size)
    row_counts = df.groupby(['family_name', 'given_name', 'country_code']).size().reset_index(name='rows')

    # Merge row counts back into the analysis dataframe
    analysis_df = pd.merge(analysis_df, row_counts, on=['family_name', 'given_name', 'country_code'])

    # Rename columns to match the desired output structure keys (though we map them during conversion)
    analysis_df.rename(columns={'amount': 'total'}, inplace=True)

    # Convert DataFrame rows into the required JSON list format
    results = []
    for index, row in analysis_df.iterrows():
        results.append({
            "family_name": row['family_name'],
            "given_name": row['given_name'],
            "country_code": row['country_code'],
            "rows": int(row['rows']),
            "total": float(row['total'])
        })

    # Write the list of dictionaries to result.json
    with open(output_json, 'w') as f:
        import json
        json.dump(results, f, indent=4)

    print(f"Analysis complete. Results written to {output_json}")

if __name__ == '__main__':
    # Create a dummy visits.csv for testing if it doesn't exist, mimicking the example data
    try:
        pd.read_csv("visits.csv")
    except FileNotFoundError:
        print("Creating dummy visits.csv...")
        data = {
            'family_name': ['Lee', 'Weber', 'Dube', 'Kim', 'Smith', 'Lee'],
            'given_name': ['Amara', 'Thabo', 'Thabo', 'Amara', 'Tendai', 'Amara'],
            'country_code': ['FR', 'US', 'FR', 'FR', 'KE', 'FR'],
            'postcode': [31000, 10001, 69001, 69001, 80100, 31000],
            'amount': [372.50, 363.00, 71.50, 327.00, 462.25, 100.00] # Added an extra visit for Lee in FR to test grouping/counting
        }
        dummy_df = pd.DataFrame(data)
        dummy_df.to_csv("visits.csv", index=False)

    analyze_visits()
