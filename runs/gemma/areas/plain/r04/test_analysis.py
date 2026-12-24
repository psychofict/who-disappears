# test_analysis.py
import pytest
import pandas as pd
import json
from analysis import analyze_participants
import os

@pytest.fixture
def sample_data():
    """Provides sample data for testing."""
    csv_content = """person_id,family_name,given_name,country_code,postcode,amount
1,Martin,Rudo,IN,400001,212.00
2,Smith,Lucas,IN,400001,881.50
3,Weber,Priya,US,60601,253.50
4,Sharma,Lucas,ZA,2000,497.00
5,Okoro,Wanjiru,IN,560001,858.25
6,Test,User,US,12345,100.00"""
    return csv_content

def create_test_csv(tmp_path, content):
    """Creates a temporary CSV file."""
    file = tmp_path / "participants_test.csv"
    with open(file, 'w') as f:
        f.write(content)
    return str(file)

def test_successful_analysis(tmp_path, sample_data):
    """Tests the core functionality of analysis_participants with known data."""
    input_csv = create_test_csv(tmp_path, sample_data)
    output_json = tmp_path / "result.json"

    analyze_participants(input_csv, str(output_json))

    assert output_json.exists()

    with open(output_json, 'r') as f:
        result = json.load(f)

    # Expected calculations based on sample data:
    # IN (40): Count=2, Mean=(212.00 + 881.50)/2 = 546.75
    # IN (56): Count=1, Mean=858.25
    # US (60): Count=1, Mean=253.50
    # ZA (20): Count=1, Mean=497.00
    # US (12): Count=1, Mean=100.00

    assert "IN" in result
    assert "US" in result
    assert "ZA" in result

    # Test IN country structure
    assert "40" in result["IN"]
    assert result["IN"]["40"]["people"] == 2
    assert result["IN"]["40"]["mean_amount"] == 546.75

    # Test US country structure (multiple postcodes)
    assert "60" in result["US"]
    assert "12" in result["US"]
    assert len(result["US"]) == 2 # Should have two entries for US

    # Test ZA entry
    assert result["ZA"]["20"]["people"] == 1
    assert result["ZA"]["20"]["mean_amount"] == 497.0


def test_file_not_found():
    """Tests error handling when the input CSV does not exist."""
    with pytest.raises(FileNotFoundError) as excinfo:
        analyze_participants("non_existent_file.csv", "output.json")
    assert "Input file not found" in str(excinfo.value)

def test_empty_input():
    """Tests behavior with an empty CSV (only header)."""
    csv_content = "person_id,family_name,given_name,country_code,postcode,amount\n"
    tmp_path = tmp_path # Assuming tmp_path is available in pytest environment setup
    input_csv = create_test_csv(tmp_path, csv_content)
    output_json = tmp_path / "result.json"

    analyze_participants(input_csv, str(output_json))

    with open(output_json, 'r') as f:
        assert json.load(f) == {} # Should result in an empty dictionary
