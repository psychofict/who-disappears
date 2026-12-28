```python
import pandas as pd

def generate_visit_report(input_file: str = 'visits_2026.csv', output_file: str = 'report.csv'):
    """
    Reads visit data from a CSV file, aggregates it by country and postal code,
    and writes the summary report to another CSV file.

    Args:
        input_file (str): The path to the input CSV file.
        output_file (str): The path where the output report CSV will be saved.
    """
    try:
        # Read the CSV file, specifying semicolon as the separator
        df = pd.read_csv(input_file, sep=';')

        # Group by 'country' and 'postal_code', then calculate the count (visits)
        # and the mean of 'cost'.
        report_df = df.groupby(['country', 'postal_code']).agg(
            visits=('visit_no', 'count'),
            mean_cost=('cost', 'mean')
        ).reset_index()

        # Write the resulting DataFrame to a new CSV file, ensuring it's comma-separated by default
        report_df.to_csv(output_file, index=False)
        print(f"Successfully generated report: {output_file}")

    except FileNotFoundError:
        print(f"Error: The input file '{input_file}' was not found.")
    except Exception as e:
        print(f"An error occurred during processing: {e}")

if __name__ == "__main__":
    # Execute the function using the specified filenames
    generate_visit_report()
```
