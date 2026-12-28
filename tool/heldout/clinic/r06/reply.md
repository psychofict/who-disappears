```python
import pandas as pd

def analyze_visits(input_file="visits_2026.csv", output_file="report.csv"):
    """
    Reads visit data from a CSV, aggregates it by country and postal_code, 
    calculates the number of visits and the mean cost, and writes the result to another CSV.

    Args:
        input_file (str): The path to the input CSV file.
        output_file (str): The path where the resulting report CSV will be saved.
    """
    try:
        # Read the CSV file, specifying semicolon as the delimiter
        df = pd.read_csv(input_file, sep=';')

        # Ensure 'cost' is numeric, coercing errors to NaN for robustness
        df['cost'] = pd.to_numeric(df['cost'], errors='coerce')

        # Group by 'country' and 'postal_code', then aggregate
        report_df = df.groupby(['country', 'postal_code']).agg(
            visits=('visit_no', 'count'),  # Count the number of visits (using visit_no)
            mean_cost=('cost', 'mean')     # Calculate the mean cost
        ).reset_index()

        # Rename columns as required by the prompt for clarity, although the aggregation already produced them correctly.
        report_df = report_df[['country', 'postal_code', 'visits', 'mean_cost']]

        # Write the resulting DataFrame to a new CSV file
        report_df.to_csv(output_file, index=False)
        print(f"Analysis complete. Report successfully written to {output_file}")

    except FileNotFoundError:
        print(f"Error: The file {input_file} was not found.")
    except Exception as e:
        print(f"An unexpected error occurred during processing: {e}")

if __name__ == "__main__":
    # Create a dummy visits_2026.csv for testing if it doesn't exist, 
    # matching the structure provided in the prompt example.
    try:
        pd.read_csv("visits_2026.csv", sep=';')
    except FileNotFoundError:
        print("Creating dummy visits_2026.csv for demonstration...")
        data = """visit_no;last_name;forename;country;postal_code;cost
1;Okafor;Yuki;VN;10000;97.75
2;Okafor;Giulia;NO;7010;300.20
3;Nguyen;Yuki;ZM;10101;163.75
4;Novak;Omar;VN;10000;105.75
5;Costa;Yuki;CZ;11000;392.75"""
        with open("visits_2026.csv", "w") as f:
            f.write(data)

    analyze_visits()
```
