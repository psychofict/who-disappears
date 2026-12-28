```python
import pandas as pd

def analyze_enrolment(input_file="enrolment.csv", output_file="summary.csv"):
    """
    Reads enrolment data, aggregates by nationality to count students and sum fees,
    and writes the summary to a new CSV file.
    """
    try:
        # Read the enrolment CSV file
        df = pd.read_csv(input_file)

        # Group by 'nationality' and aggregate:
        # 1. Count the number of students (size of the group)
        # 2. Sum the 'fee' for each group
        summary_df = df.groupby('nationality').agg({
            'student_no': 'count',  # Count students by counting student_no
            'fee': 'sum'           # Sum the fees
        })

        # Rename columns to match the required output format
        summary_df.rename(columns={
            'student_no': 'students',
            'fee': 'total_fee'
        }, inplace=True)

        # Reset index to make 'nationality' a regular column
        summary_df = summary_df.reset_index()

        # Reorder columns to match the required output: nationality, students, total_fee
        final_output = summary_df[['nationality', 'students', 'total_fee']]

        # Write the resulting DataFrame to summary.csv
        final_output.to_csv(output_file, index=False)
        print(f"Analysis complete. Summary written to {output_file}")

    except FileNotFoundError:
        print(f"Error: The file '{input_file}' was not found.")
    except Exception as e:
        print(f"An error occurred during processing: {e}")

if __name__ == "__main__":
    # This assumes enrolment.csv is in the same directory when running the script
    analyze_enrolment()
```
