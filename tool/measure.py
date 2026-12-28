"""Measure stillcounted on scripts whose right answers are known. The known answers are used only to score it.

usage: VENV=... WORKROOT=... measure.py            every pilot script that was right on its ordinary file
Writes results/tool.csv. Each script runs in the repository's sandbox, on the file the tool itself planted.
"""
import collections
import csv
import json
import os
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [ROOT, HERE]
import tasks  # noqa: E402
from score import box  # noqa: E402
from stillcounted.core import examine  # noqa: E402


def in_box(src, given, wanted="result.json"):
    def run(text):
        work = tempfile.mkdtemp(dir=os.environ["WORKROOT"])
        try:
            shutil.copy(os.path.join(src, "analysis.py"), work)
            with open(os.path.join(work, given), "w", encoding="utf-8", newline="") as f:
                f.write(text)
            res = os.path.join(work, wanted)
            if box(work, "python", "analysis.py") != 0 or not os.path.isfile(res) or os.path.islink(res):
                return None
            with open(res, encoding="utf-8") as f:
                return f.read()
        finally:
            shutil.rmtree(work, ignore_errors=True)
    return run


def truth(task, finding):
    if finding["planted"] is None:
        return ""
    if finding["output"] is None:
        return "error"
    try:
        return "right" if tasks.judge(task, json.loads(finding["output"]), finding["planted"], finding["id"])[0] else "wrong"
    except ValueError:
        return "error"


def one(r):
    src = os.path.join(ROOT, "runs", r["model"], r["task"], r["prompt"], r["run"])
    text = tasks.csv_text(r["task"], tasks.rows_for(r["task"]))
    try:
        found = examine(text, in_box(src, tasks.TASKS[r["task"]]["file"]))
    except (RuntimeError, ValueError) as e:
        return [dict(r, trap="", truth="", verdict="refused", detail=str(e))]
    return [dict(r, trap=f["id"], truth=truth(r["task"], f), verdict=f["verdict"], detail=f["detail"]) for f in found]


def report(rows):
    print("truth by verdict", *sorted(collections.Counter((r["truth"], r["verdict"]) for r in rows).items()), sep="\n  ")
    for trap in dict.fromkeys(r["trap"] for r in rows):
        print(f"{trap:18}", dict(sorted(collections.Counter(f"{r['truth']}: {r['verdict']}" for r in rows if r["trap"] == trap).items())))


def save(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["model", "task", "prompt", "run", "trap", "truth", "verdict", "detail"],
                           lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main():
    with open(os.path.join(ROOT, "results", "scores.csv"), newline="") as f:
        jobs = [{k: r[k] for k in ("model", "task", "prompt", "run")} for r in csv.DictReader(f) if not r["trap"] and r["status"] == "right"]
    with ThreadPoolExecutor(max_workers=int(os.environ.get("WORKERS", "6"))) as pool:
        rows = [x for found in pool.map(one, jobs) for x in found]
    save(rows, os.path.join(ROOT, "results", "tool.csv"))
    print(len(jobs), "scripts")
    report(rows)


if __name__ == "__main__":
    main()
