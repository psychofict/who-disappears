```python
import pandas as pd

def analyze_enrolment(input_file='enrolment.csv', output_file='summary.csv'):
    """
    Reads enrolment data, aggregates the total number of students and total fees 
    per nationality, and writes the summary to a CSV file.
    """
    try:
        # Read the csv file into a pandas DataFrame
        df = pd.read_csv(input_file)

        # Group by 'nationality' and calculate the count (number of students) 
        # and the sum of 'fee' for each group.
        summary_df = df.groupby('nationality').agg(
            students=('student_no', 'count'),  # Count the number of students
            total_fee=('fee', 'sum')           # Sum the fees
        ).reset_index()

        # Reorder columns to match the required output: nationality, students, total_fee
        summary_df = summary_df[['nationality', 'students', 'total_fee']]

        # Write the resulting DataFrame to a new CSV file
        summary_df.to_csv(output_file, index=False)
        print(f"Successfully analyzed enrolment data and wrote summary to {output_file}")

    except FileNotFoundError:
        print(f"Error: The input file '{input_file}' was not found.")
    except Exception as e:
        print(f"An error occurred during processing: {e}")

if __name__ == "__main__":
    # Create a dummy enrolment.csv for testing if it doesn't exist (optional, but good practice)
    try:
        pd.read_csv('enrolment.csv')
    except FileNotFoundError:
        print("Creating dummy enrolment.csv for demonstration...")
        data = {
            'student_no': [1, 2, 3, 4, 5],
            'surname': ['Ivanova', 'Nguyen', 'Silva', 'Banda', 'Silva'],
            'first_name': ['Giulia', 'Sofia', 'Petra', 'Chipo', 'Bruno'],
            'nationality': ['NO', 'VN', 'ZM', 'EG', 'EG'],
            'zip': [5003, 70000, 50100, 11511, 11511],
            'fee': [168.00, 367.75, 119.00, 189.20, 274.00]
        }
        dummy_df = pd.DataFrame(data)
        dummy_df.to_csv('enrolment.csv', index=False)

    # Run the analysis
    analyze_enrolment()
```
