import pandas as pd
import json

def analyze_visits(input_file='visits.csv', output_file='result.json'):
    """
    Reads visits.csv and aggregates data by person (family_name, given_name, country_code).
    
    Parameters:
    - input_file: Path to the CSV file.
    - output_file: Path for the resulting JSON file.
    
    Returns a list of dictionaries containing aggregated statistics per person.
    """
    # Read the CSV file into a DataFrame
    df = pd.read_csv(input_file)

    # Group by family_name, given_name, and country_code
    grouped_df = df.groupby(['family_name', 'given_name', 'country_code']).sum()

    # Prepare the result list with specific keys in order:
    # "rows", "total" are derived from summing count and amount respectively.
    results = []
    
    for index, row_data in grouped_df.iterrows():
        entry = {
            "family_name": int(index[0]),  # Ensure family name is treated as string/int correctly depending on input
            "given_name": str(index[1]),   # Given names might have spaces or special chars
            "country_code": index[2],      # ISO code
            "rows": int(row_data['count']),# Number of rows for this group (using reset_index count logic implicitly) 
            "total": row_data["amount"]    # Sum of amounts, ensure it's a number
        }

        results.append(entry)

    # Write the list to result.json with minimal whitespace for compactness or default formatting
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)

if __name__ == "__main__":
    analyze_visits()
