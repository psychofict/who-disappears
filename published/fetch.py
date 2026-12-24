"""Download one Zenodo record into its own folder and unpack it without running anything."""
import json
import os
import sys
import tarfile
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))


def fetch(tag):
    key, i = tag[0], int(tag[1:])
    rec = json.load(open(os.path.join(HERE, f"search-{key}.json")))["hits"][i]
    if sum(f["size"] for f in rec["files"]) > 50e6:
        return rec, "over 50 MB"
    root = os.path.join(HERE, "downloads", str(rec["id"]))
    raw, out = os.path.join(root, "files"), os.path.join(root, "unpacked")
    os.makedirs(raw, exist_ok=True)
    os.makedirs(out, exist_ok=True)
    for f in rec["files"]:
        path = os.path.join(raw, os.path.basename(f["key"]))
        if not os.path.exists(path):
            req = urllib.request.Request(f["url"], headers={"User-Agent": "research-check"})
            with urllib.request.urlopen(req, timeout=300) as r, open(path, "wb") as w:
                w.write(r.read())
        if zipfile.is_zipfile(path) and not path.endswith((".xlsx", ".docx")):
            with zipfile.ZipFile(path) as z:  # extractall strips absolute paths and ".."
                z.extractall(out)
        elif tarfile.is_tarfile(path):
            with tarfile.open(path) as t:
                t.extractall(out, filter="data")
        else:
            dest = os.path.join(out, os.path.basename(path))
            if not os.path.exists(dest):
                with open(path, "rb") as r, open(dest, "wb") as w:
                    w.write(r.read())
    return rec, out


if __name__ == "__main__":
    for tag in sys.argv[1:]:
        rec, out = fetch(tag)
        if not os.path.isdir(str(out)):
            print(tag, rec["id"], out)
            continue
        files = [os.path.relpath(os.path.join(d, f), out) for d, _, fs in os.walk(out) for f in fs]
        code = [f for f in files if f.lower().endswith((".py", ".r", ".rmd", ".ipynb", ".qmd"))]
        data = [f for f in files if f.lower().endswith((".csv", ".tsv", ".xlsx", ".xls", ".tab", ".parquet", ".dta", ".txt"))]
        print(f"== {tag} {rec['id']} {len(files)} files | code {len(code)}: {[c[-60:] for c in code[:8]]} | data {len(data)}: {[d[-50:] for d in data[:8]]}")
