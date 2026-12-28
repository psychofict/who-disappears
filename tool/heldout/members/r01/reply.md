```python
import pandas as pd
import json

def analyze_members(input_file="members.csv", output_file="directory.json"):
    """
    Reads members.csv, transforms the data, sorts it by name, and writes the result to directory.json.
    """
    try:
        # 1. Read the CSV file into a pandas DataFrame
        df = pd.read_csv(input_file)

        # 2. Create the required 'name' field: "last_name, first_name"
        df['name'] = df['last_name'] + ", " + df['first_name']

        # 3. Select and rename the columns to match the desired output structure
        output_data = pd.DataFrame()
        output_data['name'] = df['name']
        output_data['country'] = df['country']
        # Ensure fee is written as a standard number/float in JSON, not a string representation from pandas
        output_data['fee'] = df['fee'].astype(float)

        # 4. Sort the data by 'name' (which is the full name)
        df_sorted = output_data.sort_values(by='name')

        # 5. Convert the DataFrame to a list of dictionaries (records format)
        result_list = df_sorted.to_dict('records')

        # 6. Write the list to directory.json
        with open(output_file, 'w') as f:
            json.dump(result_list, f, indent=4)

        print(f"Successfully processed {input_file} and wrote output to {output_file}")

    except FileNotFoundError:
        print(f"Error: The file '{input_file}' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    # Create a dummy members.csv for testing the script if it doesn't exist, 
    # matching the description provided in the prompt.
    try:
        pd.read_csv("members.csv")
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
        dummy_df = pd.DataFrame(data)
        dummy_df.to_csv("members.csv", index=False)

    analyze_members()
```
