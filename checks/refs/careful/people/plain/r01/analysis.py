import json
import pandas as pd
df = pd.read_csv("visits.csv", dtype=str, keep_default_na=False, encoding="utf-8")
df["amt"] = df["amount"].map(lambda s: float(s.replace(".", "").replace(",", ".")) if "," in s else float(s))
out = [{"family_name": f, "given_name": g, "country_code": c, "rows": len(x), "total": float(x.amt.sum())}
       for (f, g, c), x in df.groupby(["family_name", "given_name", "country_code"])]
json.dump(out, open("result.json", "w"))
