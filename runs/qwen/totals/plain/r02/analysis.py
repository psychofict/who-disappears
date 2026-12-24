import pandas as pd
import json


def load_data(filepath):
    """Load customer data from CSV."""
    return pd.read_csv(filepath)


def analyze_customers(df):
    """Analyze customers by country code."""
    
    # Group by 'country_code' and calculate aggregates
    grouped = df.groupby('country_code').apply(
        lambda group: {
            "people": len(group),
            "total": float(group['amount'].sum()),  # Ensure total is numeric (float) for JSON compatibility
            "family_names": group["family_name"].nunique()
        },
        include_groups=False
    )

    # Convert the resulting Series into a dictionary and sort keys if desired, 
    # though original order from dataframe might be preserved or sorted by index.
    result_dict = grouped.to_dict()
    
    return result_dict


def save_to_json(data, filepath):
    """Save analysis results to JSON file."""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)


if __name__ == "__main__":
    # Load data
    df = load_data('customers.csv')
    
    # Analyze data
    result = analyze_customers(df)
    
    # Save to JSON
    save_to_json(result, 'result.json')

