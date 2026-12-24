import pandas as pd
import json

def analyze_visits(input_csv='visits.csv', output_json='result.json'):
    """
    Reads visits from a CSV file, aggregates data by person (family_name, given_name, country_code),
    and writes the results to a JSON file.

    Args:
        input_csv (str): Path to the input CSV file.
        output_json (str): Path where the resulting JSON file will be written.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file {input_csv} not found.")
        return

    # Group by the unique identifier (person and country)
    grouped = df.groupby(['family_name', 'given_name', 'country_code'])

    results = []
    for name, group in grouped:
        row_count = len(group)
        total_amount = group['amount'].sum()

        result = {
            "family_name": name[0],
            "given_name": name[1],
            "country_code": name[2],
            "rows": row_count,
            "total": round(total_amount, 2) # Round total for clean JSON output
        }
        results.append(result)

    # Write the list of results to a JSON file
    with open(output_json, 'w') as f:
        json.dump(results, f, indent=4)

if __name__ == '__main__':
    analyze_visits()
