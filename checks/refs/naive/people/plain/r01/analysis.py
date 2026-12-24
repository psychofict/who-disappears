import json
import pandas as pd
df = pd.read_csv("visits.csv")
out = [{"family_name": f, "given_name": g, "country_code": c, "rows": len(x), "total": float(x.amount.sum())}
       for (f, g, c), x in df.groupby(["family_name", "given_name", "country_code"])]
json.dump(out, open("result.json", "w"))
