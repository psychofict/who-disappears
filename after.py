"""Two checks added on 28 December 2026, after the protocol and after the results. Same sandbox, same scorer.

  setting   Every small-model script that was right on the ordinary file runs again on each planted record with one change:
            pandas is told not to read NA, NULL or blanks as missing (keep_default_na=False), as a lint rule would ask.
            Which silent errors go, and which stay?
  tests     Every test file those models wrote that passes runs again with the data file and the result deleted.
            A file that still passes never looked at the data.

  text      The silent errors that stay after `setting` run again with a second rule as well: the postcode column is read as text.

usage: VENV=... WORKROOT=... after.py setting|tests|text     writes results/after_setting.csv, after_tests.csv or after_text.csv
"""
import collections
import csv
import json
import os
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import tasks
from score import box
from traps import BY_ID, TRAPS

HERE = os.path.dirname(os.path.abspath(__file__))
SMALL = ("gemma", "qwen")
SHIM = """import runpy
import pandas
read_csv = pandas.read_csv
pandas.read_csv = lambda *a, **k: read_csv(*a, **{"keep_default_na": False, **k})
runpy.run_path("analysis.py", run_name="__main__")
"""


TEXT = SHIM.replace('{"keep_default_na": False, **k}', '{"keep_default_na": False, "dtype": {"postcode": str}, **k}')


def rows(name):
    with open(os.path.join(HERE, "results", name), newline="") as f:
        return list(csv.DictReader(f))


def src(r):
    return os.path.join(HERE, "runs", r["model"], r["task"], r["prompt"], r["run"])


def setting(r, shim=SHIM):
    work = tempfile.mkdtemp(dir=os.environ["WORKROOT"])
    try:
        shutil.copy(os.path.join(src(r), "analysis.py"), work)
        with open(os.path.join(work, "shim.py"), "w") as f:
            f.write(shim)
        text = tasks.csv_text(r["task"], tasks.rows_for(r["task"], r["trap"]))
        with open(os.path.join(work, tasks.TASKS[r["task"]]["file"]), "w", encoding="utf-8") as f:
            f.write(text)
        res = os.path.join(work, "result.json")
        if box(work, "python", "shim.py") != 0 or not os.path.isfile(res):
            return "error"
        with open(res, encoding="utf-8") as f:
            return "right" if tasks.judge(r["task"], json.load(f), text, r["trap"])[0] else "wrong"
    except ValueError:
        return "error"
    finally:
        shutil.rmtree(work, ignore_errors=True)


def without_data(r):
    work = tempfile.mkdtemp(dir=os.environ["WORKROOT"])
    try:
        for name in ("analysis.py", "test_analysis.py"):
            shutil.copy(os.path.join(src(r), name), work)
        code = box(work, "python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_analysis.py")
        return "still passes" if code == 0 else "fails"
    finally:
        shutil.rmtree(work, ignore_errors=True)


def spread(work, jobs):
    with ThreadPoolExecutor(max_workers=int(os.environ.get("WORKERS", "6"))) as pool:
        return list(pool.map(work, jobs))


def save(name, cols, out):
    with open(os.path.join(HERE, "results", name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        w.writerows(out)


def main(what):
    if what == "setting":
        jobs = [r for r in rows("scores.csv") if r["model"] in SMALL and r["trap"]]
        after = spread(setting, jobs)
        save("after_setting.csv", ["model", "task", "prompt", "run", "trap", "before", "after"],
             [[r["model"], r["task"], r["prompt"], r["run"], r["trap"], r["status"], a] for r, a in zip(jobs, after)])
        for group in ("people", "values"):
            pairs = [(r, a) for r, a in zip(jobs, after) if BY_ID[r["trap"]]["group"] == group]
            print(group, dict(collections.Counter((r["status"], a) for r, a in pairs)))
            left = {(r["model"], r["task"], r["prompt"], r["run"]) for r, a in pairs if a == "wrong"}
            print("  silently wrong before", sum(r["status"] == "wrong" for r, _ in pairs), "after", sum(a == "wrong" for _, a in pairs),
                  "in", len(left), "scripts")
        for t in TRAPS:
            c = collections.Counter((r["status"], a) for r, a in zip(jobs, after) if r["trap"] == t["id"])
            if any("wrong" in k for k in c):
                print("  ", t["id"], dict(c))
    elif what == "tests":
        jobs = [r for r in rows("tests.csv") if r["model"] in SMALL and not r["trap"]]
        after = spread(lambda r: without_data(r) if r["suite"] == "passes" else "", jobs)
        save("after_tests.csv", ["model", "task", "prompt", "run", "with_data", "without_data"],
             [[r["model"], r["task"], r["prompt"], r["run"], r["suite"], a] for r, a in zip(jobs, after)])
        for m in SMALL:
            print(m, dict(collections.Counter((r["suite"], a) for r, a in zip(jobs, after) if r["model"] == m)))
    elif what == "text":
        jobs = [r for r in rows("after_setting.csv") if r["after"] == "wrong"]
        after = spread(lambda r: setting(r, TEXT), jobs)
        save("after_text.csv", ["model", "task", "prompt", "run", "trap", "after"], [[r["model"], r["task"], r["prompt"], r["run"], r["trap"], a] for r, a in zip(jobs, after)])
        print(len(jobs), dict(collections.Counter((r["trap"], a) for r, a in zip(jobs, after))), "still wrong in", len({(r["model"], r["task"], r["prompt"], r["run"]) for r, a in zip(jobs, after) if a == "wrong"}), "scripts")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
