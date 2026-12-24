import pandas as pd

def analyze_visits(input_csv="visits.csv", output_json="result.json"):
    """
    Reads visits.csv, aggregates data by person (family_name, given_name, country_code),
    and writes the results to result.json.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file {input_csv} not found.")
        return

    # Group by the unique identifier for a person and aggregate
    grouped = df.groupby(['family_name', 'given_name', 'country_code']).agg({
        'postcode': 'first',  # Keep one representative postcode, although it might not be strictly necessary for the output schema
        'amount': 'sum',
        'family_name': 'count' # Use count on any column to get row count
    }).reset_index()

    # Rename columns according to the required output structure
    grouped = grouped.rename(columns={
        'amount': 'total',
        'family_name': 'rows' # This is a bit of a hack since we used family_name for counting, let's fix it below
    })

    # Correct aggregation using size() for row count
    grouped = df.groupby(['family_name', 'given_name', 'country_code']).size().reset_index(name='rows')
    
    # Calculate total amount separately to ensure accuracy and structure matches exactly
    totals = df.groupby(['family_name', 'given_name', 'country_code'])['amount'].sum().reset_index()
    totals = totals.rename(columns={'amount': 'total'})

    # Merge the row count and total
    result_df = pd.merge(grouped, totals, on=['family_name', 'given_name', 'country_code'])

    # Convert DataFrame to the required list of dictionaries format
    output_data = result_df.to_dict('records')

    # Write the result to JSON
    with open(output_json, 'w') as f:
        import json
        json.dump(output_data, f, indent=4)

if __name__ == '__main__':
    analyze_visits()
