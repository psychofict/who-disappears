import pytest
import pandas as pd
import json
from analysis import analyze_participants

# Setup fixture for creating a dummy participants.csv file
@pytest.fixture
def sample_data():
    """Returns the data used for testing."""
    return [
        ["person_id", "family_name", "given_name", "country_code", "postcode", "amount"],
        [1, "Martin", "Rudo", "IN", "400001", 212.00],
        [2, "Smith", "Lucas", "IN", "400001", 881.50],
        [3, "Weber", "Priya", "US", "60601", 253.50],
        [4, "Sharma", "Lucas", "ZA", "2000", 497.00],
        [5, "Okoro", "Wanjiru", "IN", "560001", 858.25]
    ]

def create_csv(filename, data):
    with open(filename, 'w', newline='') as f:
        writer = pd.io.csv.writer(f)
        writer.writerows(data)

@pytest.fixture(scope="module")
def setup_test_environment():
    """Sets up the test environment by creating necessary files."""
    INPUT_FILE = "participants_test.csv"
    OUTPUT_FILE = "result_test.json"
    create_csv(INPUT_FILE, sample_data())
    return INPUT_FILE, OUTPUT_FILE

def read_result_json(filename):
    with open(filename, 'r') as f:
        return json.load(f)

def test_successful_analysis(setup_test_environment):
    """Tests the main logic of analysis_participants with known input."""
    input_file, output_file = setup_test_environment
    
    analyze_participants(input_file, output_file)
    
    results = read_result_json(output_file)

    # Expected outcome based on sample data:
    # IN (40xx): Area '40' -> Count 2, Mean (212+881.5)/2 = 546.75
    # IN (56xx): Area '56' -> Count 1, Mean 858.25
    # US (60xx): Area '60' -> Count 1, Mean 253.50
    # ZA (20xx): Area '20' -> Count 1, Mean 497.00
    
    expected = {
        "IN": {
            "40": {"people": 2, "mean_amount": 546.75},
            "56": {"people": 1, "mean_amount": 858.25}
        },
        "US": {
            "60": {"people": 1, "mean_amount": 253.5}
        },
        "ZA": {
            "20": {"people": 1, "mean_amount": 497.0}
        }
    }

    assert results == expected

def test_file_not_found():
    """Tests error handling when the input file does not exist."""
    with pytest.raises(FileNotFoundError) as excinfo:
        analyze_participants("non_existent_file.csv", "out.json")
    assert "The file non_existent_file.csv was not found." in str(excinfo.value)

def test_missing_columns():
    """Tests error handling when required columns are missing."""
    dummy_data = [["id", "name"], [1, "Test"]]
    create_csv("bad_schema.csv", dummy_data)
    
    with pytest.raises(ValueError) as excinfo:
        analyze_participants("bad_schema.csv", "out.json")
    assert "Input CSV must contain 'country_code', 'postcode', and 'amount' columns." in str(excinfo.value)

def test_empty_input():
    """Tests behavior with an empty input file."""
    create_csv("empty.csv", [["id", "name"]]) # Only headers
    analyze_participants("empty.csv", "out.json")
    
    with open("out.json", 'r') as f:
        results = json.load(f)
        assert results == {}
