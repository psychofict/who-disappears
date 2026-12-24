import pandas as pd
import json
from typing import Dict

def analyze_customers(input_filepath: str = 'customers.csv', output_filepath: str = 'result.json') -> None:
    """
    Reads customer data from a CSV file, performs aggregation by country_code, 
    and writes the results to a JSON file.

    The resulting structure is an object keyed by country_code; each value is:
    {"people": number of rows, "total": sum of amount, "family_names": number of different family names}.

    Args:
        input_filepath: Path to the input customers CSV file.
        output_filepath: Path where the result JSON file will be written.
    """
    try:
        # Read the CSV file into a pandas DataFrame
        df = pd.read_csv(input_filepath)

        if df.empty:
            results = {}
        else:
            # Group by country_code and aggregate the required metrics
            grouped = df.groupby('country_code')
            
            analysis_data = []
            for code, group in grouped:
                people_count = len(group)
                total_amount = group['amount'].sum()
                unique_family_names = group['family_name'].nunique()
                
                analysis_data.append({
                    "country_code": code,
                    "people": people_count,
                    "total": total_amount,
                    "family_names": unique_family_names
                })

            # Convert the list of dictionaries into the required nested structure: 
            # {country_code: {"people": ..., "total": ..., "family_names": ...}}
            results = {item['country_code']: {
                "people": item['people'], 
                "total": item['total'], 
                "family_names": item['family_names']
            } for item in analysis_data}

    except FileNotFoundError:
        print(f"Error: Input file not found at {input_filepath}")
        return
    except Exception as e:
        print(f"An error occurred during processing: {e}")
        return

    # Write the final result to a JSON file
    try:
        with open(output_filepath, 'w') as f:
            json.dump(results, f, indent=4)
        print(f"Successfully analyzed data and wrote results to {output_filepath}")
    except Exception as e:
        print(f"Error writing output file {output_filepath}: {e}")

if __name__ == '__main__':
    # Example usage (assuming customers.csv is present)
    analyze_customers()
