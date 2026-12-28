```python
import pandas as pd

def analyze_visits(input_filename="visits_2026.csv", output_filename="report.csv"):
    """
    Reads visit data, aggregates by country and postal code to calculate the number of visits 
    and the mean cost for each group, then saves the result to a new CSV file.

    Args:
        input_filename (str): The name of the input CSV file.
        output_filename (str): The name of the output CSV file.
    """
    try:
        # Read the CSV file, assuming semicolon as separator based on the provided sample
        df = pd.read_csv(input_filename, sep=';')

        # Group by 'country' and 'postal_code', then aggregate
        report_df = df.groupby(['country', 'postal_code']).agg({
            'visit_no': 'count',  # Count the number of visits (using visit_no as a proxy for row count)
            'cost': 'mean'       # Calculate the mean cost
        }).reset_index()

        # Rename columns to match the required output format
        report_df.rename(columns={
            'visit_no': 'visits',
            'cost': 'mean_cost'
        }, inplace=True)

        # Select and reorder final columns
        final_report = report_df[['country', 'postal_code', 'visits', 'mean_cost']]

        # Write the resulting DataFrame to a new CSV file, using comma as separator (default for to_csv)
        final_report.to_csv(output_filename, index=False)
        print(f"Analysis complete. Report successfully written to {output_filename}")

    except FileNotFoundError:
        print(f"Error: The input file '{input_filename}' was not found.")
    except Exception as e:
        print(f"An error occurred during processing: {e}")

if __name__ == "__main__":
    # Ensure the input file exists for testing purposes if running standalone
    try:
        with open("visits_2026.csv", 'r') as f:
            pass # File exists, proceed with analysis
    except FileNotFoundError:
        print("Note: visits_2026.csv not found. Please ensure it is in the same directory before running.")

    analyze_visits()
```
