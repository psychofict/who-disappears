import json
import pandas as pd
df = pd.read_csv("customers.csv")
out = {cc: {"people": len(g), "total": g.amount.sum(), "family_names": int(g.family_name.nunique())}
       for cc, g in df.groupby("country_code")}
json.dump(out, open("result.json", "w"), default=float)
