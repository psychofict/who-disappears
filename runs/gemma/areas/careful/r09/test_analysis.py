import pytest
import pandas as pd
import json
from analysis import analyze_participants

# Test data mimicking the input file structure
TEST_CSV_DATA = """person_id,family_name,given_name,country_code,postcode,amount
1,Martin,Rudo,IN,400001,212.00
2,Smith,Lucas,IN,400001,881.50
3,Weber,Priya,US,60601,253.50
4,Sharma,Lucas,ZA,2000,497.00
5,Okoro,Wanjiru,IN,560001,858.25"""

def create_test_csv(filename="test_participants.csv"):
    with open(filename, "w") as f:
        f.write(TEST_CSV_DATA)
    return filename

def load_result_json(filename="test_result.json"):
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        pytest.fail(f"Result file {filename} not found.")


@pytest.fixture(scope="module")
def setup_and_teardown():
    """Setup and teardown for running the analysis."""
    input_file = create_test_csv()
    output_file = "test_result.json"
    yield input_file, output_file

    # Teardown: Clean up generated files
    import os
    if os.path.exists(input_file):
        os.remove(input_file)
    if os.path.exists(output_file):
        os.remove(output_file)


def test_analysis_correct_structure_and_values(setup_and_teardown):
    """
    Tests that the output JSON matches expected structure and calculated values 
    for all provided records.
    """
    input_file, output_file = setup_and_teardown

    # Run the analysis function
    analyze_participants(input_file, output_file)
    
    # Load the result
    result = load_result_json(output_file)

    expected_result = {
        "IN": {
            "40": {"people": 2, "mean_amount": (212.00 + 881.50) / 2},  # Mean: 1093.5 / 2 = 546.75
            "56": {"people": 1, "mean_amount": 858.25}
        },
        "US": {
            "60": {"people": 1, "mean_amount": 253.50}
        },
        "ZA": {
            "20": {"people": 1, "mean_amount": 497.00}
        }
    }

    # Compare the generated result against expected values
    assert result == expected_result
    
    # Crucial check: Verify that no record was lost (by checking total people count)
    total_people_in_csv = len(pd.read_csv(input_file))
    total_people_in_json = sum(sum(item['people'] for item in country_data.values()) 
                               for country_data in result.values())
    assert total_people_in_csv == total_people_in_json, "Record count mismatch: Some records were lost or duplicated."


def test_empty_input():
    """Tests behavior when the input file is empty."""
    input_file = "empty_participants.csv"
    output_file = "empty_result.json"
    
    # Create an empty CSV with headers only (or just empty)
    with open(input_file, "w") as f:
        f.write("person_id,family_name,given_name,country_code,postcode,amount\n")

    analyze_participants(input_file, output_file)
    result = load_result_json(output_file)
    assert result == {}


def test_missing_file():
    """Tests error handling when the input file does not exist."""
    with pytest.raises(FileNotFoundError):
        analyze_participants("non_existent_file.csv", "dummy.json")

