import pandas as pd
import json

def analyze_customers(input_file='customers.csv', output_file='result.json'):
    """
    Reads customers.csv and writes result.json containing aggregated data per country_code.
    
    The structure of result.json is: {country_code: {"people": count, "total": sum_amount, "family_names": unique_count}}
    """
    df = pd.read_csv(input_file)

    results = {}

    for _, row in df.iterrows():
        country = row['country_code']
        
        if country not in results:
            results[country] = {
                'people': 0,
                'total': 0.0,
                'family_names': set()
            }

        # Update counters for the current country entry
        results[country]['people'] += 1
        results[country]['total'] += row['amount']
        results[country]['family_names'].add(row['family_name'])

    # Convert sets to lists before saving to JSON (JSON does not support sets)
    final_output = {}
    for country, data in results.items():
        final_output[country] = {
            "people": data["people"],
            "total": round(data["total"], 2),  # Rounding to avoid floating point precision issues
            "family_names": len(data["family_names"])
        }

    with open(output_file, 'w') as f:
        json.dump(final_output, f)

if __name__ == "__main__":
    analyze_customers()
