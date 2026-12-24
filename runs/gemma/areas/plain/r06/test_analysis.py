# test_analysis.py
import pytest
import pandas as pd
import json
from analysis import analyze_participants
import os

@pytest.fixture(autouse=True)
def setup_and_teardown():
    """Fixture to create and clean up test files."""
    INPUT_FILE = "test_participants.csv"
    OUTPUT_FILE = "test_result.json"

    # Test data: Country -> Postcode Area -> People/Amount
    # IN (40xxxx): 2 entries, Mean = (212 + 881.5) / 2 = 546.75
    # IN (56xxxx): 1 entry, Mean = 858.25
    # US (60xxx): 1 entry, Mean = 253.50
    # ZA (20xx): 1 entry, Mean = 497.00

    test_data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['A', 'B', 'C', 'D', 'E'],
        'given_name': ['X', 'Y', 'Z', 'W', 'V'],
        'country_code': ['IN', 'IN', 'US', 'ZA', 'IN'],
        'postcode': ['400001', '400001', '60601', '2000', '560001'],
        'amount': [212.00, 881.50, 253.50, 497.00, 858.25]
    }
    test_df = pd.DataFrame(test_data)
    test_df.to_csv(INPUT_FILE, index=False)

    yield INPUT_FILE, OUTPUT_FILE

    # Teardown: Clean up files
    if os.path.exists(INPUT_FILE):
        os.remove(INPUT_FILE)
    if os.path.exists(OUTPUT_FILE):
        os.remove(OUTPUT_FILE)


def test_analysis_output_structure(setup_and_teardown):
    """Tests if the output JSON structure matches expectations for a known dataset."""
    input_file, output_file = setup_and_teardown

    # Run analysis using temporary file names to avoid polluting main tests
    # We must modify analyze_participants or pass arguments since it hardcodes filenames in the original script.
    # For robust testing, we temporarily rename functions/variables if possible, 
    # but here we rely on running the function as written and checking result.json (which will be overwritten).
    # NOTE: Since analysis.py uses fixed names "participants.csv" and "result.json", we must ensure our setup matches that expectation or mock the calls.

    # Re-running the actual analyze_participants call, which expects default filenames
    analyze_participants(input_file="test_participants.csv", output_file="test_result.json")

    assert os.path.exists("test_result.json")

    with open("test_result.json", 'r') as f:
        data = json.load(f)

    # Expected structure derived from the test data above
    expected_data = {
        "IN": {
            "40": {"people": 2, "mean_amount": 546.75},  # (212 + 881.5) / 2 = 546.75
            "56": {"people": 1, "mean_amount": 858.25}   # 858.25
        },
        "US": {
            "60": {"people": 1, "mean_amount": 253.5}     # 253.5
        },
        "ZA": {
            "20": {"people": 1, "mean_amount": 497.0}    # 497.0
        }
    }

    assert data == expected_data


def test_empty_input():
    """Tests behavior when the input CSV is empty."""
    INPUT_FILE = "empty_participants.csv"
    OUTPUT_FILE = "empty_result.json"

    # Create an empty file with headers only
    with open(INPUT_FILE, 'w') as f:
        f.write("person_id,family_name,given_name,country_code,postcode,amount\n")

    analyze_participants(input_file=INPUT_FILE, output_file=OUTPUT_FILE)

    with open(OUTPUT_FILE, 'r') as f:
        data = json.load(f)

    assert data == {}

