```python
import pandas as pd

def analyze_visits(input_filename='visits_2026.csv', output_filename='report.csv'):
    """
    Reads visit data, aggregates by country and postal code to calculate 
    visit count and mean cost, and writes the result to a CSV file.

    Args:
        input_filename (str): The path to the input CSV file.
        output_filename (str): The path where the report CSV will be saved.
    """
    try:
        # Read the CSV file. Assuming semicolon as delimiter based on the sample provided.
        df = pd.read_csv(input_filename, sep=';')

        # 1. Group by 'country' and 'postal_code'
        # 2. Calculate the number of visits (count)
        # 3. Calculate the mean cost
        report_df = df.groupby(['country', 'postal_code']).agg(
            visits=('visit_no', 'size'),  # Use size to count rows in the group
            mean_cost=('cost', 'mean')    # Calculate the mean of the 'cost' column
        ).reset_index()

        # Rename columns as per requirements if necessary (though aggregation already created them)
        report_df.columns = ['country', 'postal_code', 'visits', 'mean_cost']

        # Write the resulting DataFrame to a CSV file
        report_df.to_csv(output_filename, index=False)
        print(f"Successfully generated report: {output_filename}")

    except FileNotFoundError:
        print(f"Error: The file '{input_filename}' was not found.")
    except Exception as e:
        print(f"An error occurred during processing: {e}")

if __name__ == "__main__":
    # Create a dummy visits_2026.csv to ensure the script runs for testing based on the provided sample
    data = """visit_no;last_name;forename;country;postal_code;cost
1;Okafor;Yuki;VN;10000;97.75
2;Okafor;Giulia;NO;7010;300.20
3;Nguyen;Yuki;ZM;10101;163.75
4;Novak;Omar;VN;10000;105.75
5;Costa;Yuki;CZ;11000;392.75"""
    with open('visits_2026.csv', 'w') as f:
        f.write(data)

    # Run the analysis
    analyze_visits()
```
