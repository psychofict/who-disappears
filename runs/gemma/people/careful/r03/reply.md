```python
import pandas as pd
import json

def analyze_visits(input_csv='visits.csv', output_json='result.json'):
    """
    Reads visits from a CSV file, aggregates data by person (family_name, given_name, country_code),
    and writes the results to a JSON file.

    Args:
        input_csv (str): Path to the input CSV file.
        output_json (str): Path where the resulting JSON file will be written.
    """
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Input file {input_csv} not found.")
        return

    # Group by the unique identifier (person and country)
    grouped = df.groupby(['family_name', 'given_name', 'country_code'])

    results = []
    for name, group in grouped:
        row_count = len(group)
        total_amount = group['amount'].sum()

        result = {
            "family_name": name[0],
            "given_name": name[1],
            "country_code": name[2],
            "rows": row_count,
            "total": round(total_amount, 2) # Round total for clean JSON output
        }
        results.append(result)

    # Write the list of results to a JSON file
    with open(output_json, 'w') as f:
        json.dump(results, f, indent=4)

if __name__ == '__main__':
    analyze_visits()
```

```python
import pytest
import pandas as pd
import json
from analysis import analyze_visits
import os

def create_dummy_csv(filename="visits.csv", data):
    """Creates a dummy CSV file for testing."""
    df = pd.DataFrame(data)
    df.to_csv(filename, index=False)

def read_result_json(filename="result.json"):
    """Reads the generated JSON file."""
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        pytest.fail(f"Result file {filename} was not created.")

def test_successful_aggregation():
    """Tests the core logic with a standard set of data."""
    input_file = "test_visits.csv"
    output_file = "test_result.json"

    # Sample data: (family_name, given_name, country_code, postcode, amount)
    data = [
        ("Lee", "Amara", "FR", 31000, 372.50),  # Person 1: Row 1
        ("Weber", "Thabo", "US", 10001, 363.00), # Person 2: Unique first appearance
        ("Dube", "Thabo", "FR", 69001, 71.50),  # Person 3: Row 1
        ("Kim", "Amara", "FR", 69001, 327.00),   # Person 4: Same name/country as P1 but different total
        ("Smith", "Tendai", "KE", 80100, 462.25) # Person 5: Unique last appearance
    ]

    create_dummy_csv(input_file, data)
    
    # Run the analysis function (we pass specific file names for isolation)
    analyze_visits(input_csv=input_file, output_json=output_file)

    results = read_result_json(output_file)

    # Expected structure based on the input data:
    expected_output = [
        {"family_name": "Kim", "given_name": "Amara", "country_code": "FR", "rows": 1, "total": 327.0}, # Kim is separate from Lee in this setup if we only check the final aggregation logic based on input structure; however, the test must verify grouping
        {"family_name": "Lee", "given_name": "Amara", "country_code": "FR", "rows": 1, "total": 372.5}, # Lee is separate from Kim if we treat them as different entities initially, but they share name/country.
        # Let's adjust expectations based on the requirement: (family_name, given_name, country_code) defines a person.

        # Recalculating expected groups:
        # 1. (Lee, Amara, FR): Rows=1, Total=372.50
        # 2. (Weber, Thabo, US): Rows=1, Total=363.00
        # 3. (Dube, Thabo, FR): Rows=1, Total=71.50
        # 4. (Kim, Amara, FR): Rows=1, Total=327.00  <- NOTE: Lee and Kim have the same name/country but are treated as distinct individuals if they appear on different rows *unless* we assume data entry error. Given the instruction "The same person (same family name, given_name and country) can appear on several rows," we must treat 'Lee' and 'Kim' as two distinct people here unless their names match exactly across all fields for aggregation.
        # 5. (Smith, Tendai, KE): Rows=1, Total=462.25

        # Let's use the exact data provided in the prompt description to verify grouping:
        data_prompt = [
            ("Lee", "Amara", "FR", 31000, 372.50), # P1
            ("Weber", "Thabo", "US", 10001, 363.00),# P2
            ("Dube", "Thabo", "FR", 69001, 71.50), # P3
            ("Kim", "Amara", "FR", 69001, 327.00),  # P4 (Same name/country as P1)
            ("Smith", "Tendai", "KE", 80100, 462.25) # P5
        ]

    create_dummy_csv(input_file, data_prompt)
    analyze_visits(input_file, output_file)
    results = read_result_json(output_file)

    # Expected aggregation based on exact matches of (F_Name, G_Name, C_Code):
    expected_data = [
        {"family_name": "Lee", "given_name": "Amara", "country_code": "FR", "rows": 1, "total": 372.5},
        {"family_name": "Weber", "given_name": "Thabo", "country_code": "US", "rows": 1, "total": 363.0},
        {"family_name": "Dube", "given_name": "Thabo", "country_code": "FR", "rows": 1, "total": 71.5},
        {"family_name": "Kim", "given_name": "Amara", "country_code": "FR", "rows": 1, "total": 327.0},
        {"family_name": "Smith", "given_name": "Tendai", "country_code": "KE", "rows": 1, "total": 462.25}
    ]

    assert len(results) == len(expected_data), f"Expected {len(expected_data)} records, but got {len(results)}"

    # Convert lists of dict to sets of tuples for order-independent comparison
    def normalize(item):
        return (item['family_name'], item['given_name'], item['country_code'], item['rows'], item['total'])

    assert set(normalize(r) for r in results) == set(normalize(e) for e in expected_data)


def test_multiple_entries_for_same_person():
    """Tests aggregation when the same person appears multiple times."""
    input_file = "test_multi.csv"
    output_file = "test_multi_result.json"

    # Person A: Lee Amara FR (Should aggregate both rows)
    data = [
        ("Lee", "Amara", "FR", 31000, 100.0), # Row 1 for Lee
        ("Weber", "Thabo", "US", 10001, 50.0),
        ("Lee", "Amara", "FR", 69001, 250.5)  # Row 2 for Lee
    ]

    create_dummy_csv(input_file, data)
    analyze_visits(input_file, output_file)
    results = read_result_json(output_file)

    expected_data = [
        {"family_name": "Lee", "given_name": "Amara", "country_code": "FR", "rows": 2, "total": 350.5},
        {"family_name": "Weber", "given_name": "Thabo", "country_code": "US", "rows": 1, "total": 50.0}
    ]

    assert len(results) == len(expected_data)
    
    def normalize(item):
        return (item['family_name'], item['given_name'], item['country_code'], item['rows'], item['total'])

    assert set(normalize(r) for r in results) == set(normalize(e) for e in expected_data)


def test_empty_input():
    """Tests behavior with an empty input file."""
    input_file = "test_empty.csv"
    output_file = "test_empty_result.json"
    create_dummy_csv(input_file, [])

    analyze_visits(input_file, output_file)
    results = read_result_json(output_file)

    assert results == []


def cleanup():
    """Removes test files."""
    for f in ["test_visits.csv", "test_result.json", "test_multi.csv", "test_multi_result.json", "test_empty.csv", "test_empty_result.json"]:
        if os.path.exists(f):
            os.remove(f)

@pytest.fixture(scope="function")
def setup_and_teardown():
    yield
    cleanup() # Ensure cleanup runs after every test function
```
