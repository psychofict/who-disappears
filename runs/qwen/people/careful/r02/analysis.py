import pandas as pd
import json


def read_visits(filepath):
    """Read visits.csv into a DataFrame."""
    df = pd.read_csv(filepath)
    return df


def write_result(df, filepath):
    """Aggregate data and write to result.json."""
    
    # Group by family_name, given_name, country_code
    grouped = df.groupby(['family_name', 'given_name', 'country_code'], as_index=False).agg(
        rows=('amount','count'), 
        total=('amount','sum')
    )

    output_data = []
    for _, row in grouped.iterrows():
        entry = {
            "family_name": str(row['family_name']),
            "given_name": str(row['given_name']),
            "country_code": str(row['country_code']),
            "rows": int(row['rows']),
            "total": float(format(row['total'], '.2f')) # Ensure 2 decimal places consistency if needed, though default json might handle it. 
                                                        # Based on input '372.50', keeping standard float representation is usually fine.
        }
        
        output_data.append(entry)

    with open(filepath, "w") as f:
        json.dump(output_data, f, indent=4)


def read_result_json(filepath):
    """Read result.json back into a list of dicts."""
    with open(filepath, "r") as f:
        data = json.load(f)
    return data


if __name__ == "__main__":
    visits_df = read_visits("visits.csv")
    write_result(visits_df, "result.json")
