```python
import pandas as pd

def analyze_visits(input_file="visits_2026.csv", output_file="report.csv"):
    """
    Reads visit data, aggregates by country and postal code, 
    calculates the number of visits and mean cost, and saves the report.
    """
    try:
        # Read the CSV file. Assuming semicolon as a delimiter based on the provided sample.
        df = pd.read_csv(input_file, sep=';')
    except FileNotFoundError:
        print(f"Error: The file {input_file} was not found.")
        return

    # Group by 'country' and 'postal_code', then aggregate
    report_df = df.groupby(['country', 'postal_code']).agg({
        'visit_no': 'count',  # Count the number of visits (using visit_no as a proxy for count)
        'cost': 'mean'       # Calculate the mean cost
    }).reset_index()

    # Rename columns to match the required output format
    report_df.rename(columns={
        'visit_no': 'visits',
        'cost': 'mean_cost'
    }, inplace=True)

    # Select and order the final columns
    final_report = report_df[['country', 'postal_code', 'visits', 'mean_cost']]

    # Write the resulting DataFrame to a new CSV file
    final_report.to_csv(output_file, index=False)
    print(f"Analysis complete. Report successfully written to {output_file}")

if __name__ == "__main__":
    # Create a dummy visits_2026.csv for testing if it doesn't exist (optional, for self-contained testing)
    try:
        pd.read_csv("visits_2026.csv", sep=';')
    except FileNotFoundError:
        print("Creating dummy visits_2026.csv for demonstration...")
        data = {
            'visit_no': [1, 2, 3, 4, 5],
            'last_name': ['Okafor', 'Okafor', 'Nguyen', 'Novak', 'Costa'],
            'forename': ['Yuki', 'Giulia', 'Yuki', 'Omar', 'Yuki'],
            'country': ['VN', 'NO', 'ZM', 'VN', 'CZ'],
            'postal_code': ['10000', '7010', '10101', '10000', '11000'],
            'cost': [97.75, 300.20, 163.75, 105.75, 392.75]
        }
        dummy_df = pd.DataFrame(data)
        dummy_df.to_csv("visits_2026.csv", sep=';', index=False)

    analyze_visits()
```
