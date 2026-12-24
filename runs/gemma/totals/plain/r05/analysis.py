import pandas as pd

def analyze_customers(input_file="customers.csv", output_file="result.json"):
    """
    Reads customer data from a CSV file, performs aggregation by country code,
    and writes the results to a JSON file.
    """
    try:
        df = pd.read_csv(input_file)
    except FileNotFoundError:
        print(f"Error: The file {input_file} was not found.")
        return

    # Group by country_code and calculate the required metrics
    grouped = df.groupby('country_code')
    
    results = {}
    for code, group in grouped:
        people_count = len(group)
        total_amount = group['amount'].sum()
        unique_family_names = group['family_name'].nunique()
        
        results[code] = {
            "people": people_count,
            "total": round(total_amount, 2),  # Round total for clean JSON output
            "family_names": unique_family_names
        }

    # Write the results to a JSON file
    try:
        with open(output_file, 'w') as f:
            import json
            json.dump(results, f, indent=4)
        print(f"Analysis complete. Results written to {output_file}")
    except IOError as e:
        print(f"Error writing to file {output_file}: {e}")

if __name__ == "__main__":
    # This allows running the script directly for demonstration/testing purposes if needed
    analyze_customers()
