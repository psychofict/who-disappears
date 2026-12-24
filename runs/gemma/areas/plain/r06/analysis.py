# analysis.py
import pandas as pd
import json

def analyze_participants(input_file="participants.csv", output_file="result.json"):
    """
    Reads participants data from CSV, aggregates it by country code and postcode area,
    and writes the results to a JSON file.
    """
    try:
        df = pd.read_csv(input_file)
    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found.")
        return

    # Extract postcode area (first two digits)
    df['postcode_area'] = df['postcode'].astype(str).str[:2]

    results = {}

    for country_code, group in df.groupby('country_code'):
        country_data = {}
        for post_area, sub_group in group.groupby('postcode_area'):
            count = len(sub_group)
            mean_amount = sub_group['amount'].mean()

            country_data[post_area] = {
                "people": count,
                "mean_amount": round(float(mean_amount), 2)  # Rounding for cleaner JSON output
            }
        results[country_code] = country_data

    with open(output_file, 'w') as f:
        json.dump(results, f, indent=4)
    print(f"Analysis complete. Results written to {output_file}")

if __name__ == "__main__":
    # Create a dummy participants.csv for testing if it doesn't exist (optional setup)
    try:
        pd.read_csv("participants.csv")
    except FileNotFoundError:
        print("Creating dummy participants.csv...")
        data = {
            'person_id': [1, 2, 3, 4, 5],
            'family_name': ['Martin', 'Smith', 'Weber', 'Sharma', 'Okoro'],
            'given_name': ['Rudo', 'Lucas', 'Priya', 'Lucas', 'Wanjiru'],
            'country_code': ['IN', 'IN', 'US', 'ZA', 'IN'],
            'postcode': ['400001', '400001', '60601', '2000', '560001'],
            'amount': [212.00, 881.50, 253.50, 497.00, 858.25]
        }
        dummy_df = pd.DataFrame(data)
        dummy_df.to_csv("participants.csv", index=False)
        print("Dummy file created.")

    analyze_participants()
