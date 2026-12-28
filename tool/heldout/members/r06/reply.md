```python
import pandas as pd

def analyze_members(input_csv='members.csv', output_json='directory.json'):
    """
    Reads members.csv, transforms the data into a specific JSON format, 
    sort by name, and writes to directory.json.
    """
    try:
        # Read the CSV file
        df = pd.read_csv(input_csv)

        # Create the required 'name' field: "Last Name, First Name"
        df['name'] = df['last_name'] + ', ' + df['first_name']

        # Select and rename columns to match the desired JSON structure
        output_data = pd.DataFrame()
        output_data['name'] = df['name']
        output_data['country'] = df['country']
        # Ensure fee is written as a standard number/string in JSON, not numpy type
        output_data['fee'] = df['fee'].astype(float)

        # Sort the DataFrame by 'name'
        df_sorted = output_data.sort_values(by='name')

        # Convert the sorted DataFrame to a list of dictionaries (JSON format)
        records = df_sorted.to_dict('records')

        # Write the list of records to directory.json
        with open(output_json, 'w') as f:
            import json
            json.dump(records, f, indent=4)
        
        print(f"Successfully processed {len(df)} members and wrote data to {output_json}")

    except FileNotFoundError:
        print(f"Error: The file '{input_csv}' was not found.")
    except Exception as e:
        print(f"An error occurred during processing: {e}")

if __name__ == "__main__":
    # Create a dummy members.csv for testing if it doesn't exist (optional, useful for self-testing)
    try:
        pd.read_csv('members.csv')
    except FileNotFoundError:
        print("Creating dummy members.csv for demonstration...")
        data = {
            'member_no': [1, 2, 3, 4, 5],
            'first_name': ['Linh', 'Chipo', 'Erik', 'Tariq', 'Linh'],
            'last_name': ['Hassan', 'Rossi', 'Nguyen', 'Silva', 'Hassan'],
            'country': ['BR', 'BR', 'BR', 'EG', 'BR'],
            'postcode': [70040, 40020, 20040, 21500, 70040],
            'fee': [157.00, 250.00, 184.00, 394.20, 255.75]
        }
        pd.DataFrame(data).to_csv('members.csv', index=False)
    
    analyze_members()
```
