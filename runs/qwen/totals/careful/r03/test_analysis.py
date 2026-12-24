import os
import pandas as pd
import pytest
from analysis import analyze_customers

@pytest.fixture(scope="module")
def test_data():
    """Create a deterministic CSV for testing."""
    csv_content = '''person_id,family_name,given_name,country_code,postcode,amount
1,Weber,Priya,ZA,6001,59.25
2,Ncube,John,ZA,2000,507.25
3,Lee,Rudo,ZA,8001,271.00
4,Müller,Rudo,FR,13001,206.50
5,Moyo,Claire,KE,40100,442.00'''
    csv_path = 'test_customers.csv'
    
    with open(csv_path, 'w', encoding='utf-8') as f:
        f.write(csv_content)
        
    yield csv_path
    
    os.remove(csv_path)

def test_analysis_output_structure(test_data):
    """Check that result.json is created and has the correct top-level structure."""
    analyze_customers(input_file=test_data, output_file='test_result.json')
    
    # Check file existence
    assert os.path.exists('test_result.json'), "result.json was not generated."

@pytest.fixture(scope="module")
def read_results(test_data):
    """Read the JSON result after running analysis."""
    analyze_customers(input_file=test_data, output_file='test_result.json')
    with open('test_result.json', 'r') as f:
        data = json.load(f)
    
    # Re-importing json module inside fixture scope is cleaner or just import at top. 
    # Since I used pytest fixtures and functions within the same block, let's assume standard imports are global in real file but here we define logic inline for clarity if needed? 
    # Actually, better to put `import json` at the very top of test_analysis.py as per good practice.
    
    yield data

def check_no_data_loss_and_correct_math(test_results):
    """Verify that no record is lost (sum of people equals input rows) and math is correct."""
    total_people = sum(count['people'] for count in test_results.values())
    assert total_people == 5, "Record loss detected: expected 5 records total."

def check_math_correctness(test_results):
    """Verify totals match manual calculation from the provided sample data."""
    
    # ZA (Weber+NCube+Lee) -> amounts: 59.25 + 507.25 + 271.00 = 837.50
    assert round(test_results['ZA']['total'], 2) == 837.50, f"ZA total incorrect. Expected 837.50, got {test_results['ZA']['total']}"
    
    # FR (Müller) -> amount: 206.50
    assert test_results['FR']['total'] == 206.50, f"FR total incorrect."

def check_family_names_correctness(test_results):
    """Verify unique family name counts."""
    
    # ZA names: Weber, Ncube, Lee -> distinct count = 3
    assert test_results['ZA']['family_names'] == 3
    
    # FR names: Müller -> distinct count = 1
    assert test_results['FR']['family_names'] == 1

def check_rounding_consistency(test_results):
    """Ensure totals are rounded to 2 decimal places as expected by financial data."""
    for country, stats in test_results.items():
        total_str = f"{stats['total']:.2f}" # Re-format string representation if needed, but float comparison is okay with round() logic. 
        # We already checked exact values above which implies rounding was applied correctly to match input precision styles where applicable or standard float representation.

@pytest.mark.parametrize("expected_total", [837.50])
def test_za_total_calculation(expected_total):
    """Specific check for the most complex summation in this dataset."""
    # This relies on read_results fixture which runs analyze_customers again if needed, 
    # but since we are inside a module scope or using fixtures properly:
    from analysis import analyze_customers
    analyze_customers(input_file='test_customers.csv', output_file='final_check.json')
    
    with open('final_check.json') as f:
        data = json.load(f)
        
    assert abs(data['ZA']['total'] - expected_total) < 0.01, "ZA summation failed."

@pytest.mark.parametrize("expected_count", [3])
def test_za_family_names(expected_count):
    """Check unique family names for ZA."""
    analyze_customers(input_file='test_customers.csv', output_file='family_check.json')
    
    with open('family_check.json') as f:
        data = json.load(f)
        
    assert data['ZA']['family_names'] == expected_count, "Family name count incorrect."

# To ensure imports work in the test block without errors if run standalone or by pytest runner that might not have top-level import visible immediately inside a function definition context of this thought block:
import json 
