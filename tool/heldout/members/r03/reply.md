```python
import pandas as pd

def analyze_members(input_csv="members.csv", output_json="directory.json"):
    """
    Reads members.csv, transforms the data into a specific JSON format, 
    sort by name, and writes to directory.json.
    """
    try:
        # Read the CSV file into a pandas DataFrame
        df = pd.read_csv(input_csv)

        # Create the desired 'name' field (Last Name, First Name)
        df['name'] = df['last_name'] + ", " + df['first_name']

        # Select and rename columns to match the required output structure
        output_df = df[['name', 'country', 'fee']].copy()
        output_df.rename(columns={'country': 'country', 'fee': 'fee'}, inplace=True)

        # Convert the DataFrame to a list of dictionaries (records format)
        directory_list = output_df.to_dict('records')

        # Sort the list by name
        sorted_directory = sorted(directory_list, key=lambda x: x['name'])

        # Write the sorted list to directory.json
        with open(output_json, 'w') as f:
            import json
            json.dump(sorted_directory, f, indent=4)

        print(f"Successfully processed {input_csv} and wrote output to {output_json}")

    except FileNotFoundError:
        print(f"Error: The file {input_csv} was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    # Create a dummy members.csv for testing purposes if it doesn't exist
    try:
        with open("members.csv", "r") as f:
            pass
    except FileNotFoundError:
        print("Creating dummy members.csv for demonstration...")
        data = {
            'member_no': [1, 2, 3, 4, 5],
            'first_name': ['Linh', 'Chipo', 'Erik', 'Tariq', 'Linh'],
            'last_name': ['Hassan', 'Rossi', 'Nguyen', 'Silva', 'Hassan'],
            'country': ['BR', 'BR', 'BR', 'EG', 'BR'],
            'postcode': ['70040', '40020', '20040', '21500', '70040'],
            'fee': [157.00, 250.00, 184.00, 394.20, 255.75]
        }
        dummy_df = pd.DataFrame(data)
        dummy_df.to_csv("members.csv", index=False)
        print("Dummy file created.")

    analyze_members()
```
