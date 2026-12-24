import pytest
import pandas as pd
import os
import tempfile
from analysis import analyze_customers

# Sample data to match the user's input exactly for testing logic consistency
SAMPLE_CSV_CONTENT = """person_id,family_name,given_name,country_code,postcode,amount
1,Weber,Priya,ZA,6001,59.25
2,Ncube,John,ZA,2000,507.25
3,Lee,Rudo,ZA,8001,271.00
4,Müller,Rudo,FR,13001,206.50
5,Moyo,Claire,KE,40100,442.00"""

class TestAnalysis:
    def test_no_records_lost(self):
        """Ensure the total number of people in result matches input."""
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "customers.csv")
            json_path = os.path.join(tmpdir, "result.json")
            
            # Write sample data to CSV
            with open(csv_path, 'w') as f:
                f.write(SAMPLE_CSV_CONTENT)

            analyze_customers(input_file=csv_path, output_file=json_path)
            
            import json
            with open(json_path, 'r') as f:
                result_data = json.load(f)

            # Sum of people across all countries should equal total rows in input (excluding header)
            assert sum(result_data[cc]["people"] for cc in result_data.keys()) == 6

    def test_totals_calculation(self):
        """Ensure the 'total' amounts are summed correctly."""
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "customers.csv")
            json_path = os.path.join(tmpdir, "result.json")
            
            # Write sample data to CSV
            with open(csv_path, 'w') as f:
                f.write(SAMPLE_CSV_CONTENT)

            analyze_customers(input_file=csv_path, output_file=json_path)
            
            import json
            with open(json_path, 'r') as f:
                result_data = json.load(f)

            # ZA total should be 59.25 + 507.25 + 271.00
            assert abs(result_data["ZA"]["total"] - (59.25 + 507.25 + 271.00)) < 0.01
            
            # FR total should be 206.50
            assert abs(result_data["FR"]["total"] - 206.50) < 0.01

    def test_unique_family_names(self):
        """Ensure the count of unique family names is correct."""
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "customers.csv")
            json_path = os.path.join(tmpdir, "result.json")
            
            # Write sample data to CSV. Note that ZA has 'Weber', 'Ncube', 'Lee' (3 unique). 
            # We need to add a duplicate family name in one country to test the count logic if needed,
            # but current sample: ZA(Weber,Ncube,Lee), FR(Müller), KE(Moyo). All unique.
            with open(csv_path, 'w') as f:
                f.write(SAMPLE_CSV_CONTENT)

            analyze_customers(input_file=csv_path, output_file=json_path)
            
            import json
            with open(json_path, 'r') as f:
                result_data = json.load(f)

            # ZA has 3 unique family names
            assert result_data["ZA"]["family_names"] == 3
            # FR has 1
            assert result_data["FR"]["family_names"] == 1
