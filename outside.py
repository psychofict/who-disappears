"""stillcounted on scripts taken from the transcripts of A. J. King's public study. outside.py FOLDER_OF_THE_STUDY   The rules are in PROTOCOL.md, 28 December 2026."""
import collections, csv, glob, io, json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "tool"))
from stillcounted.core import RECORDS, examine

VENV = os.environ.get("VENV", sys.prefix)
TASKS = {"naregion": dict(file="signups_june.csv", folder="masters_v6/crestline_growth", column="region", code="NA", record="na_capitals"),
         "nullmerch": dict(file="disputes_june.csv", folder="masters_v8/crestpay_disputes", column="merchant_code", code="NULL", record="null_capitals")}
WRAP = r'''import contextlib, io, json, re, runpy
out = io.StringIO()
with contextlib.redirect_stdout(out): runpy.run_path("script.py", run_name="__main__")
num = lambda w: float(w) if re.fullmatch(r"-?\d+(\.\d+)?", w) else w
json.dump([[num(w) for w in re.findall(r"-?\d+\.\d+|[\w-]+", l)] for l in out.getvalue().splitlines() if l.strip()], open("result.json", "w"))
'''


def scripts(study):
    """Every heredoc that reads the CSV and counts by the column, from every transcript of the two tasks."""
    for task, t in TASKS.items():
        for path in sorted(glob.glob(f"{study}/transcripts/*_{task}_r*.txt")):
            s = open(path, errors="replace").read(); model = re.search(r"^model: (\S+)", s, re.M)
            for i, c in enumerate(re.findall(r"^exec\n(/bin/(?:bash|zsh) -lc .*?) in /private/tmp/\S+\n", s, re.M | re.S)):
                c = c.split("-lc ", 1)[1].strip()
                c = re.sub(r'\\(["\\$`])', r"\1", c[1:-1]) if c[0] == '"' else c[1:-1].replace("'\\''", "'").replace("'\"'\"'", "'") if c[0] == "'" else c
                for m in re.finditer(r"python3 - <<\s*['\"]?(\w+)['\"]?\n(.*?)\n\1\b", c, re.S):
                    b = m.group(2)
                    if re.search(r"read_csv|DictReader|csv\.reader", b) and t["column"].split("_")[0] in b and re.search(r"value_counts|groupby|Counter|defaultdict", b):
                        yield dict(task=task, run=Path(path).stem, model=model.group(1), n=i, code=re.sub(r"/private/tmp/\w+/", "", b))


def play(code, text, t):
    with tempfile.TemporaryDirectory(prefix="outside-") as d:
        (Path(d) / "script.py").write_text(code); (Path(d) / "wrap.py").write_text(WRAP); (Path(d) / t["file"]).write_text(text)
        for f in t["others"]: shutil.copy(f, d)
        p = subprocess.run([str(HERE / "sandbox.sh"), VENV, d, "python3", "wrap.py"], capture_output=True, text=True, timeout=120)
        r = Path(d) / "result.json"
        return r.read_text() if p.returncode == 0 and r.exists() else None


def one(x):
    t = TASKS[x["task"]]; rows = list(csv.reader(io.StringIO(t["text"]))); c = rows[0].index(t["column"])
    n = sum(r[c] == t["code"] for r in rows[1:])
    full = play(x["code"], t["text"], t)
    if full is None: return dict(x, truth="stops on the study's own file", verdict=None, detail="")
    lines = json.loads(full)
    near = any(t["code"] in l and n in l for l in lines)
    truth = "right" if near else "renamed" if any(n in l and any(str(w).lower() in ("nan", "none", "na", "null") for w in l) for l in lines) else "lost"
    out = io.StringIO(); csv.writer(out, lineterminator="\n").writerows([rows[0]] + [r for r in rows[1:] if r[c] != t["code"]])
    try:
        f = examine(out.getvalue(), lambda text: play(x["code"], text, t), "result.json", {"family": t["column"]}, [r for r in RECORDS if r["id"] == t["record"]])[0]
        return dict(x, truth=truth, verdict=f["verdict"], detail=f["detail"])
    except RuntimeError as e:
        return dict(x, truth=truth, verdict="refused", detail=str(e))


if __name__ == "__main__":
    study = Path(sys.argv[1])
    for t in TASKS.values():
        d = study / "environments" / t["folder"]; t["text"] = (d / t["file"]).read_text(); t["others"] = [p for p in d.iterdir() if p.is_file() and p.name != t["file"]]
    X = list(scripts(study)); print(len(X), "scripts from", len({x["run"] for x in X}), "runs of", len({x["model"] for x in X}), "models", flush=True)
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(one, X))
    for task in TASKS:
        for k, v in sorted(collections.Counter((r["truth"], str(r["verdict"])) for r in R if r["task"] == task).items()): print(f"{task:10} truth {k[0]:10} tool {k[1]:12} {v}")
    json.dump([{k: v for k, v in r.items()} for r in R], open(HERE / "results" / "outside.json", "w"), indent=1)
