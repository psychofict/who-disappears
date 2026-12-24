"""Runs inside the sandbox. Takes named functions out of a published file (without running the rest of it)
and feeds them planted values. usage: inside.py names|patents|gulf|trade|authors"""
import ast
import csv
import io
import json
import re
import sys
from typing import Any


def take(path, names):
    """Define only the named functions and constants from a source file."""
    tree = ast.parse(open(path, encoding="utf-8").read())
    keep = [n for n in tree.body if getattr(n, "name", None) in names
            or isinstance(n, ast.Assign) and any(getattr(t, "id", None) in names for t in n.targets)]
    env = {"re": re, "csv": csv, "Any": Any}
    exec(compile(ast.Module(body=keep, type_ignores=[]), path, "exec"), env)
    return env


what = sys.argv[1]
if what == "names":
    env = take("name_lists.py", {"is_valid_surname", "SURNAME_PREFIXES", "EXCLUDED_SURNAMES"})
    for name in ["Na", "NA", "NULL", "O", "김", "van der Merwe", "Sibanda", "Shikongo"]:
        print(f"surname {name!r}: {'kept' if env['is_valid_surname'](name) else 'dropped'}")
elif what == "patents":
    env = take("prepare.py", {"clean_row", "derive_query_postcode", "INPUT_FIELDS", "CLEANING_FIELDS",
                              "US_ZIP_RE", "US_TERMINAL_ZIP_RE", "SE_POSTCODE_RE", "SE_LEADING_POSTCODE_RE"})
    env["CLEANING_FIELDS"] = ()  # imported from another module; the planted rows carry none of these fields
    text = "ctry_code,city,postal_code,address\nNA,Windhoek,10005,x\nKR,Seoul,04524,x\nZW,Bulawayo,,x\nZA,Pretoria,0002,x\n"
    for row in csv.DictReader(io.StringIO(text)):
        c = env["clean_row"](row)
        print(row["city"], "->", "ctry_code", repr(c["ctry_code"]), "postcode", repr(env["derive_query_postcode"](c)[0]))
elif what == "gulf":
    import pandas as pd
    nb = json.load(open("core.ipynb"))
    cell = next("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code" and "read_csv(INPUT)" in "".join(c["source"]))
    loading = cell[cell.index("df = pd.read_csv(INPUT)"):cell.index("expected_countries")]
    raw = pd.read_csv("data.csv", dtype=str)
    first = float(raw.loc[0, "val"])
    for label, value in (("as published", f"{first}"), ("one value written with a decimal comma", str(first).replace(".", ","))):
        planted = raw.copy()
        planted.loc[0, "val"] = value
        planted.to_csv("planted.csv", index=False)
        env = {"pd": pd, "INPUT": "planted.csv"}
        exec(loading, env)
        df = env["df"]
        print(f"{label}: {len(df)} rows, missing val {int(df['val'].isna().sum())}, sum of val {df['val'].sum():.4f}")
elif what == "trade":
    for value in ("1234.50", "1234,50"):
        try:
            print(value, "->", float(value))  # the loader is float(r['bev_2024']) on csv.DictReader rows
        except ValueError as e:
            print(value, "-> stops:", type(e).__name__)
elif what == "authors":
    import pandas as pd
    env = take("publications.py", {"process_dataframe"})
    env.update(pd=pd, json=json)
    base = json.load(open("data/inspire.json"))[0]
    names = ["Anna Weber", "Na, Minji", "NA, MINJI", "NULL, ERIN", "Sutrisno", "van der Merwe, Johan", "O, Seyoung",
             "\uae40, \ubbfc\uc9c0", "Sibanda, Thandiwe", "Shikongo, Tangeni"]
    for name in names:
        with open("one.json", "w") as f:
            json.dump([dict(base, authors=[name])], f)
        real_print = print
        env["print"] = lambda *a: None
        df = env["process_dataframe"]("one.json")
        real_print(f"author {name!r}: {'kept' if len(df) else 'dropped'}")
