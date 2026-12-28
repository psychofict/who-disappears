```python
import pandas as pd

def analyze_members(input_csv="members.csv", output_json="directory.json"):
    """
    Reads members.csv, transforms the data, sorts it by name, and writes the result to directory.json.
    """
    try:
        # Read the CSV file into a pandas DataFrame
        df = pd.read_csv(input_csv)

        # Create the 'name' field as "Last Name, First Name"
        df['name'] = df['last_name'] + ", " + df['first_name']

        # Select and rename columns to match the desired output structure
        output_data = df[['name', 'country', 'fee']].copy()

        # Convert fee to appropriate type if necessary (though it should be fine as float/object)
        # Ensure fee is stored as a standard Python type for JSON serialization
        output_data['fee'] = output_data['fee'].astype(float).tolist()

        # Sort the DataFrame by 'name'
        df_sorted = output_data.sort_values(by='name')

        # Convert the sorted DataFrame to a list of dictionaries (JSON format)
        directory_list = df_sorted.to_dict('records')

        # Write the list to directory.json
        with open(output_json, 'w') as f:
            import json
            json.dump(directory_list, f, indent=4)

        print(f"Successfully processed members and wrote output to {output_json}")

    except FileNotFoundError:
        print(f"Error: The file {input_csv} was not found.")
    except Exception as e:
        print(f"An error occurred during processing: {e}")

if __name__ == "__main__":
    # Create a dummy members.csv for testing the script locally if it doesn't exist
    data = """member_no,first_name,last_name,country,postcode,fee
1,Linh,Hassan,BR,70040,157.00
2,Chipo,Rossi,BR,40020,250.00
3,Erik,Nguyen,BR,20040,184.00
4,Tariq,Silva,EG,21500,394.20
5,Linh,Hassan,BR,70040,255.75"""
    with open("members.csv", "w") as f:
        f.write(data)

    # Run the analysis function
    analyze_members()
```
