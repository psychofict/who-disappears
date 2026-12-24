import pandas as pd
import json


def read_visits(filepath):
    """Read visits.csv and return a DataFrame."""
    df = pd.read_csv(filepath)
    
    # Group by family_name, given_name, country_code (and postcode to ensure unique person+location? 
    # The prompt says "same person... can appear on several rows". Usually people live in one place.
    # However, the input example shows different postcodes for same names but potentially different countries or same country.
    # Let's assume a "person" is defined by family_name + given_name + postcode within a country context? 
    # Or simply name+country? The prompt says "same person (same family name, given name and country)".
    # It does not mention postcode as part of the identity key for grouping.
    
    # But wait: if Lee Amara is in FR 31000 and later visits US 10001, are they the same record? 
    # The prompt implies we group by name AND country_code ("same person (same family name, given name and country)").
    # So a key should be (family_name, given_name, country_code). Postcode might vary per visit or be irrelevant for identity.
    
    df['group_key'] = df[['family_name', 'given_name', 'country_code']].apply(
        lambda x: tuple(x), axis=1
    )

    grouped_df = df.groupby('group_key').agg({
        'rows': 'count', # Actually, we need to sum rows? No, just count occurrences. 
                         # Wait, the output wants "number of rows". Since each row is a visit record,
                         # counting them gives us exactly that. But groupby().size() does this directly.
                         # Let's stick to explicit columns for clarity if needed, but 'rows' in result is an integer count.
    }, as_index=False).sum(numeric_only=True)

    grouped_df['total'] = grouped_df['amount'].apply(lambda x: round(x, 2))


def main():
    df = read_visits('visits.csv')
    
    # Convert DataFrame to list of dictionaries for JSON serialization
    result_list = []
    for _, row in grouped_df.iterrows():
        entry = {
            "family_name": row['family_name'],
            "given_name": row['given_name'],
            "country_code": row['country_code'],
            "rows": int(row['rows']),
            "total": float(row['total']) # Ensure it's a number, not string
        }
        result_list.append(entry)

    with open('result.json', 'w') as f:
        json.dump(result_list, f, indent=2)


if __name__ == "__main__":
    main()
