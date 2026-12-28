```python
import pandas as pd

def analyze_members(input_csv="members.csv", output_json="directory.json"):
    """
    Reads members.csv, transforms the data according to specified rules, 
    sort by name, and writes the result to directory.json.
    """
    try:
        # Read the CSV file into a pandas DataFrame
        df = pd.read_csv(input_csv)

        # Create the desired 'name' field: "Last Name, First Name"
        df['full_name'] = df['last_name'] + ', ' + df['first_name']

        # Select and rename columns to match the required output structure
        output_data = pd.DataFrame({
            "name": df['full_name'],
            "country": df['country'],
            "fee": df['fee']
        })

        # Sort by name (which is now in the 'name' column)
        output_data = output_data.sort_values(by='name')

        # Convert the DataFrame to a list of dictionaries (records format)
        directory_list = output_data.to_dict('records')

        # Write the list to directory.json
        import json
        with open(output_json, 'w') as f:
            json.dump(directory_list, f, indent=4)
        
        print(f"Successfully processed {input_csv} and wrote output to {output_json}")

    except FileNotFoundError:
        print(f"Error: The file {input_csv} was not found.")
    except Exception as e:
        print(f"An error occurred during processing: {e}")

if __name__ == "__main__":
    # Create a dummy members.csv for testing purposes if it doesn't exist
    try:
        pd.read_csv("members.csv")
    except FileNotFoundError:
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
