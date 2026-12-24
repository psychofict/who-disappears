import json
import pandas as pd
df = pd.read_csv("participants.csv", dtype=str, keep_default_na=False, encoding="utf-8")
df["amt"] = df["amount"].map(lambda s: float(s.replace(".", "").replace(",", ".")) if "," in s else float(s))
out = {}
for (cc, area), g in df.groupby(["country_code", df.postcode.str[:2]]):
    out.setdefault(cc, {})[area] = {"people": len(g), "mean_amount": float(g.amt.mean())}
json.dump(out, open("result.json", "w"))
