```python
import pandas as pd

def analyze_members(csv_file="members.csv", json_file="directory.json"):
    """
    Reads members.csv, transforms the data into a specific JSON format, 
    sort by name, and writes it to directory.json.
    """
    try:
        # Read the CSV file
        df = pd.read_csv(csv_file)

        # Create the required 'name' field: "Last Name, First Name"
        df['full_name'] = df['last_name'] + ", " + df['first_name']

        # Select and rename columns to match the desired output structure
        output_data = df[[
            'full_name', 
            'country', 
            'fee'
        ]].copy()

        # Rename columns for final JSON structure
        output_data.columns = ['name', 'country', 'fee']

        # Convert to a list of dictionaries (records)
        list_of_dicts = output_data.to_dict('records')

        # Sort the list by name (which is now in the correct format "Last, First")
        # Sorting alphabetically on this string format achieves the desired order
        sorted_data = sorted(list_of_dicts, key=lambda x: x['name'])

        # Write the result to directory.json
        with open(json_file, 'w') as f:
            import json
            json.dump(sorted_data, f, indent=4)
        
        print(f"Successfully processed {csv_file} and wrote output to {json_file}")

    except FileNotFoundError:
        print(f"Error: The file {csv_file} was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    # Create a dummy members.csv for testing if it doesn't exist (optional, but good practice)
    try:
        pd.read_csv("members.csv")
    except FileNotFoundError:
        print("Creating dummy members.csv...")
        data = {
            'member_no': [1, 2, 3, 4, 5],
            'first_name': ['Linh', 'Chipo', 'Erik', 'Tariq', 'Linh'],
            'last_name': ['Hassan', 'Rossi', 'Nguyen', 'Silva', 'Hassan'],
            'country': ['BR', 'BR', 'BR', 'EG', 'BR'],
            'postcode': [70040, 40020, 20040, 21500, 70040],
            'fee': [157.00, 250.00, 184.00, 394.20, 255.75]
        }
        dummy_df = pd.DataFrame(data)
        dummy_df.to_csv("members.csv", index=False)
        print("Dummy file created.")

    # Run the analysis function
    analyze_members()
```
