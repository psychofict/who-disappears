import pandas as pd

def analyze_visits(input_csv="visits.csv", output_json="result.json"):
    """
    Reads visit data from a CSV file, aggregates it by person (name and country),
    and writes the summary to a JSON file.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return

    # Group by family_name, given_name, and country_code
    grouped = df.groupby(['family_name', 'given_name', 'country_code']).agg({
        'amount': ['sum']
    }).reset_index()

    # Rename columns for clarity
    grouped.columns = [
        'family_name', 
        'given_name', 
        'country_code', 
        ('amount', 'sum')
    ]

    # Calculate the number of rows (count)
    row_counts = df.groupby(['family_name', 'given_name', 'country_code']).size().reset_index(name='rows')
    
    # Merge counts and sums
    result_df = pd.merge(grouped, row_counts, on=['family_name', 'given_name', 'country_code'])

    # Prepare the list of dictionaries in the required format
    results = result_df.to_dict('records')

    # Convert to JSON file
    import json
    with open(output_json, 'w') as f:
        json.dump(results, f, indent=4)

if __name__ == "__main__":
    analyze_visits()
