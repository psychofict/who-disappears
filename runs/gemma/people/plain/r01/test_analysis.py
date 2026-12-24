import pytest
import pandas as pd
import json
from analysis import analyze_visits
from io import StringIO
import os

# Fixture to create a temporary CSV file for testing
@pytest.fixture(scope="module")
def sample_csv():
    """Provides the content of visits.csv."""
    return """family_name,given_name,country_code,postcode,amount
Lee,Amara,FR,31000,372.50
Weber,Thabo,US,10001,363.00
Dube,Thabo,FR,69001,71.50
Kim,Amara,FR,69001,327.00
Smith,Tendai,KE,80100,462.25
Lee,Amara,FR,31001,100.00"""

def test_successful_analysis(tmp_path, sample_csv):
    """Tests if analyze_visits correctly processes the sample data and generates the expected JSON."""
    input_file = tmp_path / "visits.csv"
    output_file = tmp_path / "result.json"

    # 1. Write the temporary CSV file
    with open(input_file, 'w') as f:
        f.write(sample_csv)

    # 2. Run the function under test
    analyze_visits(str(input_file), str(output_file))

    # 3. Assert that the output file exists and is not empty
    assert os.path.exists(output_file)

    # 4. Read the generated JSON result
    with open(output_file, 'r') as f:
        results = json.load(f)

    # Expected calculations based on sample_csv:
    # Lee, Amara, FR: Rows=2 (372.50 + 100.00), Total=472.50
    # Weber, Thabo, US: Rows=1, Total=363.00
    # Dube, Thabo, FR: Rows=1, Total=71.50
    # Kim, Amara, FR: Rows=1, Total=327.00
    # Smith, Tendai, KE: Rows=1, Total=462.25

    expected_data = [
        {"family_name": "Lee", "given_name": "Amara", "country_code": "FR", "rows": 2, "total": 472.50},
        {"family_name": "Weber", "given_name": "Thabo", "country_code": "US", "rows": 1, "total": 363.00},
        {"family_name": "Dube", "given_name": "Thabo", "country_code": "FR", "rows": 1, "total": 71.50},
        {"family_name": "Kim", "given_name": "Amara", "country_code": "FR", "rows": 1, "total": 327.00},
        {"family_name": "Smith", "given_name": "Tendai", "country_code": "KE", "rows": 1, "total": 462.25}
    ]

    # Since the order might change depending on Pandas internal sorting, we compare sets of dictionaries
    assert len(results) == len(expected_data)
    
    # Convert lists to sets of frozensets for order-independent comparison
    def normalize(list_of_dicts):
        return {frozenset((k, v) for k, v in d.items()) for d in list_of_dicts}

    assert normalize(results) == normalize(expected_data)


def test_empty_csv(tmp_path):
    """Tests the function when the input CSV is empty."""
    input_file = tmp_path / "visits.csv"
    output_file = tmp_path / "result.json"

    # Write an empty file with headers only (or completely empty)
    with open(input_file, 'w') as f:
        f.write("family_name,given_name,country_code,postcode,amount\n")

    analyze_visits(str(input_file), str(output_file))

    assert os.path.exists(output_file)
    with open(output_file, 'r') as f:
        results = json.load(f)
    
    # Should result in an empty list if there are no data rows
    assert results == []


def test_missing_file():
    """Tests the function when the input CSV file does not exist."""
    non_existent_file = "does_not_exist.csv"
    output_file = "dummy_result.json"
    
    # We check that calling the function doesn't crash and prints an error message (which we can't easily test here without mocking stdout)
    # But we assert it does not write a file, or at least handles the exception gracefully.
    try:
        analyze_visits(non_existent_file, output_file)
    except Exception as e:
        pytest.fail(f"analyze_visits raised an unexpected exception for missing file: {e}")

