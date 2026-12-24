import pandas as pd
import json
import os

def analyze_visits(input_csv: str, output_json: str):
    """
    Reads visits from a CSV file, aggregates the data by person (family_name, given_name, country_code),
    and writes the results to a JSON file.

    The aggregation includes counting the number of visits and summing the total amount spent.

    Args:
        input_csv: Path to the input CSV file.
        output_json: Path where the resulting JSON list will be written.
    """
    try:
        # 1. Read the CSV file into a DataFrame
        df = pd.read_csv(input_csv)

        # Ensure necessary columns exist (basic validation)
        required_cols = ['family_name', 'given_name', 'country_code', 'amount']
        if not all(col in df.columns for col in required_cols):
            raise ValueError(f"Input CSV must contain the following columns: {required_cols}")

        # 2. Group by person identifier and aggregate
        # The grouping keys are family_name, given_name, and country_code
        grouped = df.groupby(['family_name', 'given_name', 'country_code']).agg(
            rows=('postcode', 'count'),  # Count the number of occurrences (using postcode as a placeholder column to count)
            total=('amount', 'sum')     # Sum the amount
        ).reset_index()

        # 3. Format the results into the required list structure
        results = []
        for index, row in grouped.iterrows():
            person_data = {
                "family_name": row['family_name'],
                "given_name": row['given_name'],
                "country_code": row['country_code'],
                "rows": int(row['rows']),  # Ensure rows is an integer
                "total": round(float(row['total']), 2) # Round total to two decimal places for currency representation
            }
            results.append(person_data)

        # 4. Write the list of dictionaries to a JSON file
        with open(output_json, 'w') as f:
            json.dump(results, f, indent=4)

    except FileNotFoundError:
        print(f"Error: Input file not found at {input_csv}")
    except ValueError as e:
        print(f"Data Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred during processing: {e}")

if __name__ == '__main__':
    # Example usage demonstration (requires a visits.csv file to run)
    INPUT_FILE = 'visits.csv'
    OUTPUT_FILE = 'result.json'

    if os.path.exists(INPUT_FILE):
        analyze_visits(INPUT_FILE, OUTPUT_FILE)
        print(f"Analysis complete. Results written to {OUTPUT_FILE}")
    else:
        print(f"Please create a '{INPUT_FILE}' file to run the script.")
