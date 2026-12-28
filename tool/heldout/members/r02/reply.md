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

        # Create the 'name' field as "Last Name, First Name"
        df['name'] = df['last_name'] + ", " + df['first_name']

        # Select and rename columns to match the required output structure
        output_df = df[['name', 'country', 'fee']].copy()

        # Convert fee to a standard float (though pandas usually handles this)
        output_df['fee'] = pd.to_numeric(output_df['fee'])

        # Sort by name
        output_df = output_df.sort_values(by='name')

        # Convert the DataFrame rows into the list of dictionaries format
        directory_list = output_df.to_dict('records')

        # Write the list to the JSON file
        with open(json_file, 'w') as f:
            import json
            json.dump(directory_list, f, indent=4)
        
        print(f"Successfully processed members and wrote data to {json_file}")

    except FileNotFoundError:
        print(f"Error: The file {csv_file} was not found.")
    except Exception as e:
        print(f"An error occurred during processing: {e}")

if __name__ == "__main__":
    # Assuming members.csv is in the same directory when running this script
    analyze_members()
```
