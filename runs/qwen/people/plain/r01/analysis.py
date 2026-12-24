import json
from pathlib import Path
import pandas as pd


def load_data():
    return pd.read_csv("visits.csv")


def write_result(data):
    data = process_visits(df=data)
    
    with open('result.json', 'w') as f:
        json.dump(data, f, indent=2)

        
def process_visits(df):
    df['total'] = 0
    
    groupby_columns = ['family_name', 'given_name', 'country_code']
    grouped_data = df.groupby(groupby_columns)['amount'].sum().reset_index()
    
    result_list = []
    for _, row in grouped_data.iterrows():
        entry = {
            "family_name": row['family_name'],
            "given_name": row['given_name'],
            "country_code": row['country_code'],
            "rows": df[(df["family_name"] == row['family_name']) & 
                       (df["given_name"] == row['given_name']) & 
                       (df["country_code"] == row['country_code'])]['amount'].count(),
            "total": round(row['total'], 2) if isinstance(row['total'], float) else row['total']
        }
        result_list.append(entry)

    return result_list


if __name__ == "__main__":
    df = load_data()
    write_result(df)
