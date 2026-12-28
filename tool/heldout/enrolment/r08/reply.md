```python
import pandas as pd

def analyze_enrolment(input_file='enrolment.csv', output_file='summary.csv'):
    """
    Reads enrolment data, calculates the number of students and total fees 
    per nationality, and writes the summary to a CSV file.
    """
    try:
        # Read the enrolment CSV file
        df = pd.read_csv(input_file)

        # Ensure 'fee' is numeric, coercing errors to NaN if necessary (though unlikely with clean data)
        df['fee'] = pd.to_numeric(df['fee'], errors='coerce')

        # Group by nationality and calculate the required aggregates
        summary_df = df.groupby('nationality').agg({
            'student_no': 'count',  # Count of students (using student_no as a proxy for row count)
            'fee': 'sum'           # Sum of fees
        })

        # Rename columns to match the required output format
        summary_df.rename(columns={
            'student_no': 'students',
            'fee': 'total_fee'
        }, inplace=True)

        # Reset index to make 'nationality' a regular column
        summary_df = summary_df.reset_index()

        # Write the resulting DataFrame to the summary CSV file
        summary_df.to_csv(output_file, index=False)
        print(f"Successfully analyzed data and wrote summary to {output_file}")

    except FileNotFoundError:
        print(f"Error: The file '{input_file}' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    analyze_enrolment()
```
