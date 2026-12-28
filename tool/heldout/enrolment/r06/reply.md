```python
import pandas as pd

def analyze_enrollment(input_file='enrolment.csv', output_file='summary.csv'):
    """
    Reads enrolment data from a CSV, aggregates the count and total fee by nationality,
    and writes the summary to a new CSV file.
    """
    try:
        # Read the enrolment data
        df = pd.read_csv(input_file)

        # Group by 'nationality' and calculate the number of students (count) 
        # and the sum of fees ('fee')
        summary_df = df.groupby('nationality').agg({
            'student_no': 'count',  # Count the students
            'fee': 'sum'             # Sum the fees
        }).reset_index()

        # Rename columns to match the required output format
        summary_df.columns = ['nationality', 'students', 'total_fee']

        # Write the summary DataFrame to a new CSV file
        summary_df.to_csv(output_file, index=False)
        print(f"Successfully analyzed data and wrote summary to {output_file}")

    except FileNotFoundError:
        print(f"Error: The file '{input_file}' was not found.")
    except Exception as e:
        print(f"An error occurred during processing: {e}")

if __name__ == "__main__":
    # Create a dummy enrolment.csv for testing if it doesn't exist (optional, but helpful)
    try:
        with open('enrolment.csv', 'r') as f:
            pass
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
        print("Dummy file created.")

    analyze_enrollment()
```
