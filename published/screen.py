"""Open every remaining record of a search and list code lines that read a person-name column. Nothing is run."""
import glob
import json
import os
import re
import sys

import fetch

NAME = re.compile(r"""['"$](surname|last_?name|family_?name|first_?name|author_?name|authors?|lastname|creators|full_?name|applicant_name|inventor_name)['"]""", re.I)
OPEN = re.compile(r"mit|cc-by|cc-zero|cc0|apache|gpl|apgl|bsd|mpl|eupl|lgpl|other-open", re.I)
key, start, stop = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
hits = json.load(open(os.path.join(fetch.HERE, f"search-{key}.json")))["hits"]
for i in range(start, min(stop, len(hits))):
    h, tag = hits[i], f"{key}{i:02d}"
    mb = sum(f["size"] for f in h["files"]) / 1e6
    if not h["files"] or mb > 50 or not OPEN.search(h["licence"] or ""):
        print(tag, "passed over:", "no files" if not h["files"] else "over 50 MB" if mb > 50 else f"licence {h['licence']}", flush=True)
        continue
    try:
        _, out = fetch.fetch(tag)
    except Exception as e:
        print(tag, "download failed", type(e).__name__, flush=True)
        continue
    code, lines = 0, []
    for path in glob.glob(os.path.join(out, "**", "*"), recursive=True):
        if path.lower().endswith((".py", ".r", ".rmd", ".ipynb", ".qmd")) and os.path.isfile(path):
            code += 1
            for line in open(path, encoding="utf-8", errors="replace"):
                if NAME.search(line) and len(line) < 300:
                    lines.append(f"{os.path.basename(path)}: {line.strip()[:110]}")
    print(tag, f"{code} code files, {len(lines)} name lines", "|", " || ".join(lines[:3]), flush=True)
