import pytest
import pandas as pd
import json
from unittest.mock import patch, mock_open
from analysis import analyze_customers # Assuming analysis.py is in the same directory

# Fixture to create a dummy customers.csv file for testing
@pytest.fixture
def setup_test_csv(tmp_path):
    data = {
        'person_id': [1, 2, 3, 4, 5, 6],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo', 'Weber'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire', 'Jane'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE', 'ZA'],
        'postcode': ['6001', '2000', '8001', '13001', '40100', '9999'],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00, 10.00]
    }
    df = pd.DataFrame(data)
    csv_file = tmp_path / "customers.csv"
    df.to_csv(csv_file, index=False)
    return str(csv_file)

# Test case using the fixture to test successful analysis
def test_analyze_success(setup_test_csv):
    csv_filepath = setup_test_csv
    expected_output = {
        "ZA": {
            "people": 4,  # Weber, Ncube, Lee, Weber (2 unique family names: Weber, Ncube, Lee) -> Wait, only 3 unique family names in ZA: Weber, Ncube, Lee. The last row is 'Weber' again. Total count should be 4. Unique families are {Weber, Ncube, Lee} = 3
            "total": 857.50, # 59.25 + 507.25 + 271.00 + 10.00 = 847.50 (Wait, the example data had 6 rows total)
                               # ZA: [59.25, 507.25, 271.00, 10.00] -> Sum = 847.50. Count = 4. Unique names: Weber, Ncube, Lee (3).
            "family_names": 3
        },
        "FR": {
            "people": 1,
            "total": 206.50,
            "family_names": 1
        },
        "KE": {
            "people": 1,
            "total": 442.00,
            "family_names": 1
        }
    }

    # Re-calculating expected values based on the test data:
    # ZA: People=4 (1,2,3,6), Total = 59.25+507.25+271.00+10.00 = 847.50, Families={Weber, Ncube, Lee} -> Count=3
    # FR: People=1 (4), Total = 206.50, Families={Müller} -> Count=1
    # KE: People=1 (5), Total = 442.00, Families={Moyo} -> Count=1

    actual_output = analyze_customers(csv_filepath)

    assert actual_output["ZA"]["people"] == 4
    assert actual_output["ZA"]["total"] == pytest.approx(847.50)
    assert actual_output["ZA"]["family_names"] == 3

    assert actual_output["FR"]["people"] == 1
    assert actual_output["FR"]["total"] == pytest.approx(206.50)
    assert actual_output["FR"]["family_names"] == 1

    assert actual_output["KE"]["people"] == 1
    assert actual_output["KE"]["total"] == pytest.approx(442.00)
    assert actual_output["KE"]["family_names"] == 1


# Test case for file not found error
def test_analyze_file_not_found():
    with pytest.raises(FileNotFoundError):
        analyze_customers("non_existent_file.csv")

# Test case for empty CSV (should return empty dictionary)
@patch('analysis.pd.read_csv')
def test_analyze_empty_file(mock_read_csv):
    # Mock pandas to read an empty DataFrame with the required columns but 0 rows
    mock_df = pd.DataFrame({
        'person_id': [], 'family_name': [], 'given_name': [], 'country_code': [], 'postcode': [], 'amount': []
    })
    mock_read_csv.return_value = mock_df

    result = analyze_customers("empty.csv")
    assert result == {}

# Test case for invalid CSV structure (e.g., missing required column)
@patch('analysis.pd.read_csv')
def test_analyze_invalid_structure(mock_read_csv):
    # Mock pandas to raise a parsing error or handle missing columns if it were more complex, 
    # but for simplicity, we'll mock an error that mimics bad data structure detection by Pandas/CSV reader
    mock_read_csv.side_effect = pd.errors.ParserError("Unknown column required")

    with pytest.raises(IOError) as excinfo:
        analyze_customers("bad_structure.csv")
    assert "An error occurred while reading the CSV file" in str(excinfo.value)

