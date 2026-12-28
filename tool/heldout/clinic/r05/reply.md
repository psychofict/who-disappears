```python
import pandas as pd

def analyze_visits(input_filename="visits_2026.csv", output_filename="report.csv"):
    """
    Reads a CSV file containing visit data, aggregates the data by country and postal code 
    to calculate the number of visits and the mean cost, and writes the result to a new CSV file.

    Args:
        input_filename (str): The name of the input CSV file.
        output_filename (str): The name for the output report CSV file.
    """
    try:
        # Read the CSV file using pandas. Since the data seems semicolon-separated, 
        # we specify sep=';'.
        df = pd.read_csv(input_filename, sep=';')

        # Check if necessary columns exist
        required_columns = ['country', 'postal_code', 'cost']
        if not all(col in df.columns for col in required_columns):
            print("Error: The input CSV must contain 'country', 'postal_code', and 'cost' columns.")
            return

        # Group by country and postal_code, then aggregate
        report_df = df.groupby(['country', 'postal_code']).agg(
            visits=('visit_no', 'count'),  # Count the number of visits (using visit_no as a proxy for count)
            mean_cost=('cost', 'mean')     # Calculate the mean cost
        ).reset_index()

        # Write the resulting DataFrame to a new CSV file, ensuring it's comma-separated 
        # and without the pandas index.
        report_df.to_csv(output_filename, index=False)

        print(f"Successfully analyzed data and wrote the report to {output_filename}")

    except FileNotFoundError:
        print(f"Error: The file '{input_filename}' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    # Create a dummy visits_2026.csv for testing if it doesn't exist 
    # (This part is for local testing context, the function assumes the file exists)
    try:
        with open("visits_2026.csv", 'r') as f:
            pass
    except FileNotFoundError:
        print("Creating dummy visits_2026.csv for demonstration...")
        data = """visit_no;last_name;forename;country;postal_code;cost
1;Okafor;Yuki;VN;10000;97.75
2;Okafor;Giulia;NO;7010;300.20
3;Nguyen;Yuki;ZM;10101;163.75
4;Novak;Omar;VN;10000;105.75
5;Costa;Yuki;CZ;11000;392.75
6;Okafor;Jane;VN;10000;110.00
"""
        with open("visits_2026.csv", "w") as f:
            f.write(data)

    # Run the analysis function
    analyze_visits()
```
