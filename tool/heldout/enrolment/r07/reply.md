```python
import pandas as pd

def analyze_enrolment(input_file="enrolment.csv", output_file="summary.csv"):
    """
    Reads enrolment data, aggregates the total number of students and total fees by nationality,
    and writes the summary to a new CSV file.
    """
    try:
        # Read the input CSV file
        df = pd.read_csv(input_file)

        # Ensure 'fee' is numeric, coercing errors to NaN which will be handled by sum()
        df['fee'] = pd.to_numeric(df['fee'], errors='coerce')

        # Group by nationality and calculate the count of students and the sum of fees
        summary_df = df.groupby('nationality').agg({
            'student_no': 'count',  # Count the number of students (using student_no as a representative column)
            'fee': 'sum'             # Sum the total fee for that nationality
        }).reset_index()

        # Rename columns to match the required output format
        summary_df.columns = ['nationality', 'students', 'total_fee']

        # Write the resulting summary DataFrame to a new CSV file
        summary_df.to_csv(output_file, index=False)
        print(f"Successfully analyzed enrolment data and wrote summary to {output_file}")

    except FileNotFoundError:
        print(f"Error: The file '{input_file}' was not found.")
    except Exception as e:
        print(f"An error occurred during processing: {e}")

if __name__ == "__main__":
    # Create a dummy enrolment.csv for testing if it doesn't exist (optional, but helpful)
    try:
        pd.read_csv("enrolment.csv")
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
        dummy_df.to_csv("enrolment.csv", index=False)
        print("Dummy file created.")

    # Run the analysis
    analyze_enrolment()
```
