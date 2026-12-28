```python
import pandas as pd

def analyze_visits(input_file='visits_2026.csv', output_file='report.csv'):
    """
    Reads visit data, aggregates by country and postal code to calculate 
    the number of visits and the mean cost, and writes the result to a new CSV file.

    Args:
        input_file (str): The path to the input CSV file.
        output_file (str): The path where the output report CSV will be saved.
    """
    try:
        # Read the CSV file. Assuming semicolon as delimiter based on the provided data sample.
        df = pd.read_csv(input_file, sep=';')

        # Group by 'country' and 'postal_code', then calculate the count and mean of 'cost'
        report_df = df.groupby(['country', 'postal_code']).agg({
            'visit_no': 'count',  # Count the number of visits (using visit_no as a proxy for counting rows)
            'cost': 'mean'       # Calculate the mean cost
        }).reset_index()

        # Rename columns to match the required output format
        report_df.columns = ['country', 'postal_code', 'visits', 'mean_cost']

        # Write the resulting DataFrame to a CSV file, ensuring it uses commas as standard CSV delimiter
        report_df.to_csv(output_file, index=False)

        print(f"Analysis complete. Report successfully written to {output_file}")

    except FileNotFoundError:
        print(f"Error: The input file '{input_file}' was not found.")
    except Exception as e:
        print(f"An error occurred during processing: {e}")

if __name__ == "__main__":
    analyze_visits()
```
