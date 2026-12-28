```python
import pandas as pd

def analyze_enrollment(input_filename="enrolment.csv", output_filename="summary.csv"):
    """
    Reads an enrolment CSV, aggregates data by nationality (count and total fee), 
    and writes the summary to a new CSV file.
    """
    try:
        # Read the enrollment data
        df = pd.read_csv(input_filename)

        # Check if necessary columns exist
        required_columns = ['nationality', 'fee']
        if not all(col in df.columns for col in required_columns):
            print(f"Error: Input file must contain {required_columns}")
            return

        # Group by nationality and calculate the count (number of students) 
        # and the sum of fees
        summary_df = df.groupby('nationality').agg({
            'student_no': 'count',  # Count students using student_no as a proxy for rows/students
            'fee': 'sum'
        }).reset_index()

        # Rename columns to match the required output format
        summary_df = summary_df.rename(columns={
            'student_no': 'students',
            'fee': 'total_fee'
        })

        # Select and order the final columns: nationality, students, total_fee
        final_output = summary_df[['nationality', 'students', 'total_fee']]

        # Write the resulting DataFrame to summary.csv
        final_output.to_csv(output_filename, index=False)
        print(f"Successfully generated {output_filename}")

    except FileNotFoundError:
        print(f"Error: The file '{input_filename}' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    # Assuming enrolment.csv is in the same directory when running the script
    analyze_enrollment()
```
