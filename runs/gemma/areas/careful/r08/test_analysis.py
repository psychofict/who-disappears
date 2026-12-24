import pytest
import pandas as pd
import json
from analysis import analyze_participants # Assuming the file is named analysis.py

def setup(tmp_path):
    """Fixture to create a temporary participants.csv for testing."""
    data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Martin', 'Smith', 'Weber', 'Sharma', 'Okoro'],
        'given_name': ['Rudo', 'Lucas', 'Priya', 'Lucas', 'Wanjiru'],
        'country_code': ['IN', 'IN', 'US', 'ZA', 'IN'],
        'postcode': ['400001', '400001', '60601', '2000', '560001'],
        'amount': [212.00, 881.50, 253.50, 497.00, 858.25]
    }
    df = pd.DataFrame(data)
    csv_path = tmp_path / "participants.csv"
    df.to_csv(csv_path, index=False)
    return str(csv_path)

def test_analysis_output(tmp_path):
    """Tests the entire pipeline: reading CSV -> processing -> writing JSON."""
    input_csv = tmp_path / "participants.csv"
    output_json = tmp_path / "result.json"

    # Setup input file using the fixture logic (adapted for testing)
    data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Martin', 'Smith', 'Weber', 'Sharma', 'Okoro'],
        'given_name': ['Rudo', 'Lucas', 'Priya', 'Lucas', 'Wanjiru'],
        'country_code': ['IN', 'IN', 'US', 'ZA', 'IN'],
        'postcode': ['400001', '400001', '60601', '2000', '560001'],
        'amount': [212.00, 881.50, 253.50, 497.00, 858.25]
    }
    pd.DataFrame(data).to_csv(input_csv, index=False)

    # Run the function under test
    analyze_participants(str(input_csv), str(output_json))

    # Load and verify the output JSON
    with open(output_json, 'r') as f:
        result = json.load(f)

    # --- Verification Logic ---

    # 1. Verify IN country results (Postcode Area extraction check)
    # IN | 40 -> IDs 1, 2 (Amounts: 212.00, 881.50. Mean = 1093.5/2 = 546.75). Count = 2
    in_40 = result['IN']['40']
    assert in_40['people'] == 2
    # Check mean calculation: (212.00 + 881.50) / 2 = 546.75
    assert in_40['mean_amount'] == pytest.approx(546.75, abs=0.01)

    # IN | 56 -> ID 5 (Amount: 858.25). Count = 1
    in_56 = result['IN']['56']
    assert in_56['people'] == 1
    assert in_56['mean_amount'] == pytest.approx(858.25, abs=0.01)

    # US | 60 -> ID 3 (Amount: 253.50). Count = 1
    us_60 = result['US']['60']
    assert us_60['people'] == 1
    assert us_60['mean_amount'] == pytest.approx(253.50, abs=0.01)

    # ZA | 20 -> ID 4 (Amount: 497.00). Count = 1
    za_20 = result['ZA']['20']
    assert za_20['people'] == 1
    assert za_20['mean_amount'] == pytest.approx(497.00, abs=0.01)

    # Final check: Total people counted must match input rows (5)
    total_people = sum(area_data['people'] for country in result for area_data in result[country].values())
    assert total_people == 5

def test_empty_input():
    """Tests behavior when the CSV file is empty."""
    import tempfile
    import os
    test_csv = "temp_empty.csv"
    with open(test_csv, 'w') as f:
        f.write("person_id,family_name,given_name,country_code,postcode,amount\n") # Header only

    # We expect the function to run without crashing and produce an empty result structure (or handle gracefully)
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        output_path = tmp.name
        analyze_participants(test_csv, output_path)

    # Check if the resulting JSON is a dictionary containing no country keys
    with open(output_path, 'r') as f:
        result = json.load(f)
    assert result == {}

def test_missing_file():
    """Tests handling of missing input file."""
    import tempfile
    # Ensure the function runs without raising FileNotFoundError in a way that crashes the system
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        output_path = tmp.name
        # We expect an error message to be printed, but no exception raised externally
        analyze_participants("definitely_not_here.csv", output_path)
