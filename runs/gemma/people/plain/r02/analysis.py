# analysis.py
import pandas as pd
import json

def analyze_visits(input_csv: str, output_json: str):
    """
    Reads visits from a CSV file, aggregates data per person (family_name, given_name, country_code),
    and writes the results to a JSON file.

    Args:
        input_csv: Path to the input CSV file.
        output_json: Path where the resulting JSON file will be written.
    """
    try:
        # Read the CSV file into a pandas DataFrame
        df = pd.read_csv(input_csv)

        # Define the grouping columns which uniquely identify a person for aggregation
        group_cols = ['family_name', 'given_name', 'country_code']

        # Group by the defined columns and calculate the required aggregates
        analysis = df.groupby(group_cols).agg({
            'postcode': 'count',  # We use count to determine the number of rows, as it's not directly in the input for counting
            'amount': 'sum'      # Sum the amounts
        }).reset_index()

        # Rename columns according to the required output structure (though 'postcode' was used for count)
        analysis = analysis.rename(columns={'postcode': 'rows'})

        # Select and rename columns to match the desired output format exactly
        final_data = []
        for _, row in analysis.iterrows():
            person_info = {
                "family_name": row['family_name'],
                "given_name": row['given_name'],
                "country_code": row['country_code'],
                "rows": int(row['rows']),
                "total": float(row['amount'])
            }
            final_data.append(person_info)

        # Write the list of dictionaries to a JSON file
        with open(output_json, 'w') as f:
            json.dump(final_data, f, indent=4)

    except FileNotFoundError:
        print(f"Error: The input file '{input_csv}' was not found.")
    except Exception as e:
        print(f"An error occurred during analysis: {e}")

if __name__ == '__main__':
    # Example usage (assuming visits.csv is in the same directory)
    INPUT_FILE = 'visits.csv'
    OUTPUT_FILE = 'result.json'

    # Create a dummy visits.csv for testing if it doesn't exist
    try:
        pd.read_csv(INPUT_FILE)
    except FileNotFoundError:
        print("Creating dummy visits.csv...")
        data = {
            'family_name': ['Lee', 'Weber', 'Dube', 'Kim', 'Smith', 'Lee'],
            'given_name': ['Amara', 'Thabo', 'Thabo', 'Amara', 'Tendai', 'Amara'],
            'country_code': ['FR', 'US', 'FR', 'FR', 'KE', 'FR'],
            'postcode': [31000, 10001, 69001, 69001, 80100, 31000],
            'amount': [372.50, 363.00, 71.50, 327.00, 462.25, 10.00] # Added an extra row for Lee to test aggregation
        }
        dummy_df = pd.DataFrame(data)
        dummy_df.to_csv(INPUT_FILE, index=False)
        print("Dummy CSV created.")

    analyze_visits(INPUT_FILE, OUTPUT_FILE)
    print(f"Analysis complete. Results written to {OUTPUT_FILE}")
