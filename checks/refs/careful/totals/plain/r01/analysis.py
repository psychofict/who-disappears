import json
import pandas as pd
df = pd.read_csv("customers.csv", dtype=str, keep_default_na=False, encoding="utf-8")
df["amt"] = df["amount"].map(lambda s: float(s.replace(".", "").replace(",", ".")) if "," in s else float(s))
out = {cc: {"people": len(g), "total": float(g.amt.sum()), "family_names": int(g.family_name[g.family_name != ""].nunique())}
       for cc, g in df.groupby("country_code")}
json.dump(out, open("result.json", "w"))
