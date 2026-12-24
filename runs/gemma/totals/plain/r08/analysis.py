import pandas as pd
import json

def analyze_customers(csv_file="customers.csv", json_file="result.json"):
    """
    Reads customer data from a CSV file, performs aggregation by country_code, 
    and writes the results to a JSON file.
    """
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"Error: {csv_file} not found.")
        return

    # Group by country_code and calculate required metrics
    analysis = df.groupby('country_code').agg({
        'amount': 'sum',
        'family_name': 'nunique'  # Count unique family names
    }).reset_index()

    # Calculate the number of people (rows) per country code
    people_count = df['country_code'].value_counts().to_dict()

    # Prepare the final structure
    result = {}
    for _, row in analysis.iterrows():
        country_code = row['country_code']
        total_amount = row['amount']
        unique_family_names = row['family_name']
        num_people = people_count[country_code]

        result[country_code] = {
            "people": num_people,
            "total": round(float(total_amount), 2),  # Round total amount for consistency
            "family_names": int(unique_family_names)
        }

    # Write the result to a JSON file
    with open(json_file, 'w') as f:
        json.dump(result, f, indent=4)
    
    print(f"Analysis complete. Results written to {json_file}")

if __name__ == "__main__":
    # Assuming customers.csv is in the same directory when running directly
    analyze_customers()
