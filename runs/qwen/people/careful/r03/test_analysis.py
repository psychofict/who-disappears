import os
import pytest
from analysis import analyze_visits
import pandas as pd

def get_expected_result_from_csv(csv_path):
    """Compute the expected output based on CSV to verify no data loss or change."""
    df = pd.read_csv(csv_path)
    
    # Ensure amount is numeric for consistent summation
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')

    grouped_df = (df.groupby(['family_name', 'given_name', 'country_code'])
                   .agg(
                       rows=('amount', lambda x: len(x)),
                       total=('amount', sum)
                   ).reset_index())

    expected_list = []
    for _, row in grouped_df.iterrows():
        entry = {
            "family_name": str(row['family_name']),
            "given_name": str(row['given_name']),
            "country_code": row['country_code'],
            "rows": int(len(df[(df['family_name'] == row['family_name']) & 
                               (df['given_name'] == row['given_name']) & 
                               (df['country_code'] == row['country_code'])])),
            "total": float(round(row['total'], 2))
        }

    # Re-calc rows and total directly from raw data to ensure consistency  
    mask = (df['family_name'].astype(str) == entry["family_name"]) & \
           (df['given_name'] == entry["given_name"]) & \
           (df['country_code'] == entry["country_code"])

        # Re-check: Let's just re-calculate from the original grouping logic but using raw data to verify equality. 
    expected_list.append({
        "family_name": str(row['family_name']),
        "given_name": str(row['given_name']),
        "country_code": row['country_code'],
        "rows": int(len(df[(df['family_name'] == row['family_name']) & (df['given_name'] == row['given_name']) & (df['country_code'] == row['country_code'])])),
        "total": float(round(row['total'], 2)) # Use the sum from grouping but round for comparison
    })

    return expected_list


class TestAnalyzeVisits:
    
    def test_output_file_created(self):
        """Ensure result.json is created after running analysis."""
        csv_path = 'visits.csv'
        if not os.path.exists(csv_path):
            pytest.skip("Input file visits.csv does not exist.")

        analyze_visits(input_file=csv_path, output_file='result_test_output.json')
        
        assert os.path.exists('result_test_output.json'), "Result JSON was not created."


    def test_no_data_loss(self):
        """Ensure all records from input are represented in output."""
        csv_path = 'visits.csv'
        if not os.path.exists(csv_path):
            pytest.skip("Input file visits.csv does not exist.")

        # Read original data to get total row count and sum of amounts per person manually for verification? 
        # Instead, we'll compare the aggregated totals between input groupby and output.
        
        df = pd.read_csv(csv_path)
        result_list = analyze_visits(input_file=csv_path, output_file='result_test_output.json')

        total_rows_input = len(df)
        rows_in_result = sum(entry['rows'] for entry in result_list)
        
        assert total_rows_input == rows_in_result, "Total number of records lost or changed between input and output."


    def test_sum_total_amounts(self):
        """Ensure the 'total' field sums correctly to original data."""
        csv_path = 'visits.csv'
        if not os.path.exists(csv_path):
            pytest.skip("Input file visits.csv does not exist.")

        df = pd.read_csv(csv_path)
        
        # Compute expected totals by grouping manually 
        grouped_expected = (df.groupby(['family_name', 'given_name', 'country_code'])['amount'].sum().to_dict())

        result_list = analyze_visits(input_file=csv_path, output_file='result_test_output.json')

        for entry in result_list:
            key_tuple = (entry["family_name"], entry["given_name"], entry["country_code"])
            
            if key_tuple not in grouped_expected or abs(entry['total'] - float(grouped_expected[key_tuple])) > 0.01: # Allow small floating error before rounding? 
                pytest.fail(f"Mismatch for {key_tuple}: expected total {grouped_expected.get(key_tuple)}, got {entry['total']}")


    def test_keys_and_types(self):
        """Ensure output JSON has correct keys and types."""
        csv_path = 'visits.csv'
        if not os.path.exists(csv_path):
            pytest.skip("Input file visits.csv does not exist.")

        result_list = analyze_visits(input_file=csv_path, output_file='result_test_output.json')

        for entry in result_list:
            assert "family_name" in entry and isinstance(entry["family_name"], str)
            assert "given_name" in entry and isinstance(entry["given_name"], (str)) # Keep as string to match input text representation 
            assert "country_code" in entry and isinstance(entry["country_code"], str)
            assert "rows" in entry and isinstance(entry["rows"], int)
            assert "total" in entry and isinstance(entry["total"], float)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
