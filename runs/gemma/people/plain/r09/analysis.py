import pandas as pd
import json

def analyze_visits(input_file="visits.csv", output_file="result.json"):
    """
    Reads visits from a CSV file, aggregates data by person (family_name, given_name, country_code),
    and writes the results to a JSON file.
    """
    try:
        # Read the CSV file
        df = pd.read_csv(input_file)

        # Ensure 'amount' is numeric
        df['amount'] = pd.to_numeric(df['amount'])

        # Group by person and calculate metrics
        grouped = df.groupby(['family_name', 'given_name', 'country_code']).agg({
            'postcode': 'count',  # We count the rows per group (although postcode is not strictly necessary for counting)
            'amount': 'sum'
        }).reset_index()

        # Rename columns to match the required output structure
        grouped.rename(columns={
            'postcode': 'rows',
            'amount': 'total'
        }, inplace=True)

        # Convert DataFrame rows to a list of dictionaries (JSON format)
        results = grouped.to_dict('records')

        # Reformat the dictionary structure to match the required output:
        # {"family_name": ..., "given_name": ..., "country_code": ..., "rows": number of rows, "total": sum of amount}
        formatted_results = []
        for item in results:
            formatted_results.append({
                "family_name": item['family_name'],
                "given_name": item['given_name'],
                "country_code": item['country_code'],
                "rows": int(item['rows']),  # Ensure rows is an integer
                "total": float(item['total']) # Ensure total is a float
            })

        # Write the result to a JSON file
        with open(output_file, 'w') as f:
            json.dump(formatted_results, f, indent=4)
        print(f"Analysis complete. Results written to {output_file}")

    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found.")
    except Exception as e:
        print(f"An unexpected error occurred during analysis: {e}")

if __name__ == '__main__':
    # Example usage if run directly (assuming visits.csv exists)
    analyze_visits()
