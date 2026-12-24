# analysis.py

import pandas as pd
import json
import os

def analyze_visits(input_csv='visits.csv', output_json='result.json'):
    """
    Reads visits.csv, aggregates data by person (family_name, given_name, country_code),
    and writes the results to result.json.
    """
    try:
        # Load the CSV file
        df = pd.read_csv(input_csv)

        # Define the grouping columns that constitute a unique "person" in this context
        group_cols = ['family_name', 'given_name', 'country_code']

        # Aggregate the data
        # count() gives the number of rows (visits) for each group
        # sum('amount') gives the total amount spent for each group
        aggregated_df = df.groupby(group_cols).agg({
            'amount': ['sum', 'count']
        }).reset_index()

        # Rename columns for clarity and structure matching the requirement
        aggregated_df.columns = [
            'family_name', 
            'given_name', 
            'country_code', 
            'total',  # Sum of amount
            'rows'    # Count of rows
        ]

        # Convert the DataFrame to a list of dictionaries (JSON structure)
        results = aggregated_df.to_dict('records')

        # Reorder keys in the dictionary to match the desired output format exactly
        final_output = []
        for item in results:
            final_output.append({
                "family_name": item["family_name"],
                "given_name": item["given_name"],
                "country_code": item["country_code"],
                "rows": item["rows"],
                "total": item["total"]
            })

        # Write the result to JSON file
        with open(output_json, 'w') as f:
            json.dump(final_output, f, indent=4)
        
        print(f"Analysis complete. Results written to {output_json}")

    except FileNotFoundError:
        print(f"Error: Input file '{input_csv}' not found.")
    except Exception as e:
        print(f"An unexpected error occurred during analysis: {e}")

if __name__ == '__main__':
    # This block allows running the script directly for testing/usage if visits.csv exists
    analyze_visits()
