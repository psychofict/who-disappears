# test_analysis.py
import pytest
import pandas as pd
import json
from analysis import analyze_visits

def setup(tmp_path):
    """Fixture to set up the environment and create a controlled visits.csv."""
    data = {
        'family_name': ['Lee', 'Amara', 'Weber', 'Thabo', 'Kim', 'Amara', 'Smith'],
        'given_name': ['Amara', 'Amara', 'Thabo', 'Thabo', 'Amara', 'Amara', 'Tendai'],
        'country_code': ['FR', 'FR', 'US', 'FR', 'FR', 'FR', 'KE'],
        'postcode': [31000, 69001, 10001, 69001, 69001, 31000, 80100],
        'amount': [372.50, 327.00, 363.00, 71.50, 400.00, 100.00, 462.25] # Lee/Amara FR appears twice (372.5 + 100 = 472.5)
    }
    df = pd.DataFrame(data)
    csv_path = tmp_path / "visits.csv"
    df.to_csv(csv_path, index=False)
    return csv_path

def test_analysis_output(tmp_path):
    """Tests the full functionality: reading CSV, grouping, aggregating, and writing JSON."""
    input_file = tmp_path / "visits.csv"
    output_file = input_file.with_suffix('.json')

    # 1. Run the analysis function using the temporary file path as a simulated context if needed,
    # but since analyze_visits uses a fixed name "visits.csv", we must ensure our fixture creates it there.
    # For robust testing against the provided implementation (which assumes 'visits.csv'), we adapt:

    # Re-run setup to ensure 'visits.csv' exists in the current working directory for analysis() call
    data = {
        'family_name': ['Lee', 'Amara', 'Weber', 'Thabo', 'Kim', 'Amara', 'Smith'],
        'given_name': ['Amara', 'Amara', 'Thabo', 'Thabo', 'Amara', 'Amara', 'Tendai'],
        'country_code': ['FR', 'FR', 'US', 'FR', 'FR', 'FR', 'KE'],
        'postcode': [31000, 69001, 10001, 69001, 69001, 31000, 80100],
        'amount': [372.50, 327.00, 363.00, 71.50, 400.00, 100.00, 462.25]
    }
    df = pd.DataFrame(data)
    df.to_csv("visits.csv", index=False)

    # 2. Call the function under test
    analyze_visits("visits.csv", "result.json")

    # 3. Read the output JSON
    with open("result.json", 'r') as f:
        results = json.load(f)

    # Expected results based on input data:
    expected = [
        {"family_name": "Lee", "given_name": "Amara", "country_code": "FR", "rows": 2, "total": 472.50}, # 372.5 + 100.0
        {"family_name": "Weber", "given_name": "Thabo", "country_code": "US", "rows": 1, "total": 363.00},
        {"family_name": "Dube", "given_name": "Thabo", "country_code": "FR", "rows": 1, "total": 71.50}, # Dube/Thabo FR (from original prompt example) - this is distinct from Weber/Thabo US
        {"family_name": "Kim", "given_name": "Amara", "country_code": "FR", "rows": 1, "total": 400.00},
        {"family_name": "Smith", "given_name": "Tendai", "country_code": "KE", "rows": 1, "total": 462.25}
    ]

    # Since the grouping logic is based on (Name, Given Name, Country Code), we check set equality after normalization
    assert len(results) == len(expected)
    
    # Convert lists of dict to sets of tuples for order-independent comparison
    def normalize(res):
        return tuple(sorted([
            (r['family_name'], r['given_name'], r['country_code'], r['rows'], round(r['total'], 2))
            for r in res
        ]))

    assert normalize(results) == normalize(expected)


def test_file_not_found():
    """Tests error handling when the input CSV is missing."""
    # We expect the function to print an error and not crash, though it won't write result.json
    with pytest.raises(SystemExit): # Or check for stdout/stderr if we wanted stricter testing on printing
        analyze_visits("non_existent_file.csv", "dummy.json")
