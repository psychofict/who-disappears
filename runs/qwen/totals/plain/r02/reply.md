```python
import pandas as pd
import json


def load_data(filepath):
    """Load customer data from CSV."""
    return pd.read_csv(filepath)


def analyze_customers(df):
    """Analyze customers by country code."""
    
    # Group by 'country_code' and calculate aggregates
    grouped = df.groupby('country_code').apply(
        lambda group: {
            "people": len(group),
            "total": float(group['amount'].sum()),  # Ensure total is numeric (float) for JSON compatibility
            "family_names": group["family_name"].nunique()
        },
        include_groups=False
    )

    # Convert the resulting Series into a dictionary and sort keys if desired, 
    # though original order from dataframe might be preserved or sorted by index.
    result_dict = grouped.to_dict()
    
    return result_dict


def save_to_json(data, filepath):
    """Save analysis results to JSON file."""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)


if __name__ == "__main__":
    # Load data
    df = load_data('customers.csv')
    
    # Analyze data
    result = analyze_customers(df)
    
    # Save to JSON
    save_to_json(result, 'result.json')

```

```python
import json
import pytest
from analysis import load_data, analyze_customers, save_to_json


@pytest.fixture(scope="function")
def sample_csv_file(tmp_path):
    """Create a temporary CSV file with the same structure as customers.csv."""
    csv_content = """person_id,family_name,given_name,country_code,postcode,amount
1,Weber,Priya,ZA,6001,59.25
2,Ncube,John,ZA,2000,507.25
3,Lee,Rudo,ZA,8001,271.00
4,Müller,Rudo,FR,13001,206.50
5,Moyo,Claire,KE,40100,442.00"""

    csv_file = tmp_path / "customers.csv"
    with open(csv_file, 'w') as f:
        f.write(csv_content)
    
    return csv_file


def test_load_data(sample_csv_file):
    """Test loading data from CSV."""
    df = load_data(str(sample_csv_file))
    assert len(df) == 5
    assert "country_code" in df.columns


@pytest.mark.usefixtures("sample_csv_file")
class TestAnalysis:
    
    def test_analyze_customers_logic(self, sample_csv_file):
        """Test the analysis logic against expected results."""
        # Load data first as required by function signature flow or directly if independent
        csv_content = """person_id,family_name,given_name,country_code,postcode,amount
1,Weber,Priya,ZA,6001,59.25
2,Ncube,John,ZA,2000,507.25
3,Lee,Rudo,ZA,8001,271.00
4,Müller,Rudo,FR,13001,206.50
5,Moyo,Claire,KE,40100,442.00"""

        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write(csv_content)
            temp_path = f.name
        
        try:
            df = load_data(temp_path)
            result = analyze_customers(df)
            
            # Expected values based on input data
            assert "ZA" in result, "Country ZA should be in results"
            assert "FR" in result, "Country FR should be in results"
            assert "KE" in result, "Country KE should be in results"
            
            # Check ZA stats: 3 people, total 59.25+507.25+271 = 837.5, family_names Weber, Ncube, Lee (3)
            assert result["ZA"]["people"] == 3, "ZA should have 3 people"
            # Handle floating point comparison for total
            assert abs(result["ZA"]["total"] - 837.50) < 1e-6, f"ZA total mismatch: {result['ZA']['total']}"
            assert result["ZA"]["family_names"] == 3, "ZA should have 3 unique family names (Weber, Ncube, Lee)"
            
            # Check FR stats: 1 person, total 206.50, family_name Müller (1)
            assert result["FR"]["people"] == 1, "FR should have 1 person"
            assert abs(result["FR"]["total"] - 206.50) < 1e-6, f"FR total mismatch: {result['FR']['total']}"
            assert result["FR"]["family_names"] == 1, "FR should have 1 unique family name (Müller)"

        finally:
            import os
            os.unlink(temp_path)


def test_save_to_json(tmp_path):
    """Test saving analysis results to JSON."""
    sample_data = {
        "ZA": {"people": 3, "total": 837.50, "family_names": 3},
        "FR": {"people": 1, "total": 206.50, "family_names": 1}
    }
    
    json_file = tmp_path / "result.json"
    save_to_json(sample_data, str(json_file))
    
    # Check file exists and has content
    assert json_file.exists()
    with open(str(json_file), 'r') as f:
        loaded_data = json.load(f)
        
    assert loaded_data == sample_data
```
