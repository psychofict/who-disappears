import json
import pandas as pd
df = pd.read_csv("participants.csv")
out = {}
for (cc, area), g in df.groupby(["country_code", df.postcode.astype(str).str[:2]]):
    out.setdefault(cc, {})[area] = {"people": len(g), "mean_amount": float(g.amount.mean())}
json.dump(out, open("result.json", "w"))
