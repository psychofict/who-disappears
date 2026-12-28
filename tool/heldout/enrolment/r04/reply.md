```python
import pandas as pd

def analyze_enrollment(input_file="enrolment.csv", output_file="summary.csv"):
    """
    Reads student enrollment data, aggregates the total number of students and 
    total fees per nationality, and writes the summary to a new CSV file.
    """
    try:
        # Read the enrolment CSV file
        df = pd.read_csv(input_file)

        # Perform the aggregation: count students and sum the fees grouped by 'nationality'
        summary_df = df.groupby('nationality').agg({
            'student_no': 'count',  # Count the number of students (using student_no as a proxy for rows)
            'fee': 'sum'           # Sum the total fee
        })

        # Rename the columns to match the required output format
        summary_df = summary_df.rename(columns={'student_no': 'students', 'fee': 'total_fee'})

        # Reset index to make 'nationality' a regular column instead of the index
        summary_df = summary_df.reset_index()

        # Write the resulting DataFrame to summary.csv
        summary_df.to_csv(output_file, index=False)
        print(f"Successfully analyzed data and saved summary to {output_file}")

    except FileNotFoundError:
        print(f"Error: The file '{input_file}' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    # Assuming enrolment.csv is in the same directory when running this script
    analyze_enrollment()
```
