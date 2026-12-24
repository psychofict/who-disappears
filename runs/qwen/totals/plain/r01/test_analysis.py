import json
from analysis import analyze_customers
import pandas as pd

def setup_module(module):
    # Create a temporary customers.csv for testing based on the prompt's example data
    sample_data = {
        'person_id': [1, 2, 3, 4, 5],
        'family_name': ['Weber', 'Ncube', 'Lee', 'Müller', 'Moyo'],
        'given_name': ['Priya', 'John', 'Rudo', 'Rudo', 'Claire'],
        'country_code': ['ZA', 'ZA', 'ZA', 'FR', 'KE'],
        'postcode': [6001, 2000, 8001, 13001, 40100],
        'amount': [59.25, 507.25, 271.00, 206.50, 442.00]
    }
    
    # Write to a local file for the test run (assuming standard directory or current dir)
    pd.DataFrame(sample_data).to_csv('customers.csv', index=False)

def teardown_module(module):
    import os
    if os.path.exists('customers.csv'):
        os.remove('customers.csv')

# Or simply create it inside a function called by pytest. 
# Standard practice: put setup in conftest or just run code at module level if simple.
# Let's write the test to expect the file creation logic inline for robustness without external dependencies like conftest.py requirement assumption, 
# though usually tests live next to source. I will create a function that runs before assertions.

def test_analyze_customers():
    # Since we need 'customers.csv' to exist and match specific data, let's recreate it inside the test scope if not exists?
    # But better: The prompt implies customers.csv is given. However for pytest isolation, generating it is safer.
    
    import os
    
    # Re-create the sample CSV content exactly as described in the prompt text block
    csv_content = """person_id,family_name,given_name,country_code,postcode,amount
1,Weber,Priya,ZA,6001,59.25
2,Ncube,John,ZA,2000,507.25
3,Lee,Rudo,ZA,8001,271.00
4,Müller,Rudo,FR,13001,206.50
5,Moyo,Claire,KE,40100,442.00"""

    with open('customers.csv', 'w') as f:
        f.write(csv_content)

    # Run analysis on this generated file
    analyze_customers()
    
    # Read the result.json back and verify contents
    with open('result.json', 'r') as f:
        results = json.load(f)

    assert "ZA" in results, "ZA country code missing from results"
    assert "FR" in results, "FR country code missing from results"
    assert "KE" in results, "KE country code missing from results"

    # Verify ZA stats
    za_data = results["ZA"]
    assert za_data["people"] == 3, f"Expected ZA people=3, got {za_data['people']}"
    assert round(za_data["total"], 2) == 837.50, f"Expected ZA total=837.50, got {za_data['total']}"
    # Family names: Weber, Ncube, Lee -> unique count is 3
    assert za_data["family_names"] == 3, f"Expected ZA family_names=3, got {za_data['family_names']}"

    # Verify FR stats
    fr_data = results["FR"]
    assert fr_data["people"] == 1
    assert round(fr_data["total"], 2) == 206.50
    assert fr_data["family_names"] == 1, f"Expected Müller unique count=1, got {fr_data['family_names']}"

    # Verify KE stats
    ke_data = results["KE"]
    assert ke_data["people"] == 1
    assert round(ke_data["total"], 2) == 442.00
    assert ke_data["family_names"] == 1
    
    print("All tests passed.")
