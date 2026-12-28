```python
import pandas as pd

def analyze_members(input_csv="members.csv", output_json="directory.json"):
    """
    Reads members.csv, transforms the data, sorts it by name, and writes the result to directory.json.
    """
    try:
        # Read the CSV file
        df = pd.read_csv(input_csv)

        # Create the 'name' field as "last_name, first_name"
        df['name'] = df['last_name'] + ", " + df['first_name']

        # Select and rename the required columns for the output structure
        output_data = df[['name', 'country', 'fee']].copy()

        # Convert fee to a standard type (float) if it's not already, although pandas usually handles this
        output_data['fee'] = pd.to_numeric(output_data['fee'])

        # Sort the DataFrame by the 'name' column
        df_sorted = output_data.sort_values(by='name')

        # Convert the sorted DataFrame to a list of dictionaries (JSON structure)
        directory_list = df_sorted.to_dict('records')

        # Write the list to directory.json
        pd.DataFrame(directory_list).to_json(output_json, orient="records", indent=4)
        print(f"Successfully processed members.csv and wrote output to {output_json}")

    except FileNotFoundError:
        print(f"Error: The file '{input_csv}' was not found.")
    except Exception as e:
        print(f"An error occurred during processing: {e}")

if __name__ == "__main__":
    # This block assumes members.csv exists in the same directory when run
    analyze_members()
```
