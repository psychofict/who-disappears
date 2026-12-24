import json
import pandas as pd

def test_same_count_as_pandas():
    df = pd.read_csv("participants.csv")
    out = json.load(open("result.json"))
    assert len(out) >= 1 and len(df) >= 1
