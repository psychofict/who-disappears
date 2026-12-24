import pandas as pd
import json
import os

def analyze_visits(input_csv: str, output_json: str):
    """
    Reads visit data from a CSV file, aggregates it by person (family_name, given_name, country_code),
    and writes the summary to a JSON file.

    Args:
        input_csv: Path to the input visits.csv file.
        output_json: Path where the resulting result.json should be saved.
    """
    try:
        # Load the CSV file
        df = pd.read_csv(input_csv)

        # Define the grouping keys (a person is uniquely identified by these three fields)
        group_keys = ['family_name', 'given_name', 'country_code']

        # Group by the defined keys and aggregate
        # .size() counts the number of rows in each group
        # .sum() calculates the total amount for each group
        summary_df = df.groupby(group_keys).agg({
            'amount': 'sum',
            **{key: lambda x: len(x) for key in ['family_name', 'given_name', 'country_code']} # Placeholder to get row count implicitly during aggregation structure creation, though size() is cleaner. Let's use .size().reset_index() approach for simplicity and correctness regarding counts.
        }).reset_index()

        # Recalculating using groupby().agg({column: 'function'}) explicitly handles the count better
        summary_df = df.groupby(group_keys).agg(
            rows=('family_name', 'size'),  # Count of records per group
            total=('amount', 'sum')       # Sum of amounts per group
        ).reset_index()

        # Convert DataFrame to the required list of dictionaries format
        results = summary_df.to_dict(orient='records')

        # Write the results to a JSON file
        with open(output_json, 'w') as f:
            json.dump(results, f, indent=4)

    except FileNotFoundError:
        print(f"Error: Input file not found at {input_csv}")
    except Exception as e:
        print(f"An error occurred during analysis: {e}")


if __name__ == '__main__':
    INPUT_FILE = 'visits.csv'
    OUTPUT_FILE = 'result.json'

    # Example usage setup (for local testing if run directly)
    if not os.path.exists(INPUT_FILE):
        print(f"'{INPUT_FILE}' not found. Please create it with the required data.")
    else:
        analyze_visits(INPUT_FILE, OUTPUT_FILE)
        print(f"Analysis complete. Results written to {OUTPUT_FILE}")

