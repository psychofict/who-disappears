import pandas as pd
import json

def analyze_visits(input_csv="visits.csv", output_json="result.json"):
    """
    Reads visit data from a CSV, aggregates visits per person (family_name, given_name, country_code),
    and writes the summary to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
        return

    # Group by the unique identifiers for a person and aggregate
    analysis_df = df.groupby(['family_name', 'given_name', 'country_code']).agg({
        'amount': ['count', 'sum']
    }).reset_index()

    # Rename columns to match the required output structure
    analysis_df.columns = [
        'family_name', 
        'given_name', 
        'country_code', 
        'rows', 
        'total'
    ]

    # Convert 'total' from numpy type to standard Python float/int if necessary for JSON serialization
    analysis_df['total'] = analysis_df['total'].astype(float)


    # Convert DataFrame rows to the required list of dictionaries format
    result_list = analysis_df.to_dict('records')

    # Write the result to a JSON file
    with open(output_json, 'w') as f:
        json.dump(result_list, f, indent=4)
    
    print(f"Analysis complete. Results written to {output_json}")

if __name__ == '__main__':
    # Example usage (requires visits.csv to exist)
    analyze_visits()
