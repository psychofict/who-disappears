"""Added after the protocol: can a loss be found without knowing the right answer?

For each planted record, the same row is planted a second time with only the trap value swapped for a harmless one
(the twin). The two outputs should then differ only where the value itself appears. Scored against the known
answers in results/scores.csv. usage: VENV=... WORKROOT=... twin.py [results_dir]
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
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "results")

# Harmless values are chosen so that neither they nor their first digits occur anywhere in the ordinary files.
HARMLESS = {
    "na_country": {"country_code": "GH"},
    "na_capitals": {"family_name": "Qaro"},
    "na_normal": {"family_name": "Qaro"},
    "null_capitals": {"family_name": "Qaro"},
    "one_name": {"family_name": "Qaro"},
    "particle": {"family_name": "Qaro"},
    "one_letter": {"family_name": "Qaro"},
    "hangul": {"family_name": "Qaro", "given_name": "Nori"},
    "no_postcode": {"postcode": "1900"},
    "decimal_comma": {"amount": "1234.50"},
    "point_thousands": {"amount": "1234.50"},
    "seoul_postcode": {"postcode": "14524"},
    "pretoria_postcode": {"postcode": "9902"},
}


def output(src, task, rows):
    """The script's result.json for these rows, or None if it stops."""
    work = tempfile.mkdtemp(dir=os.environ["WORKROOT"])
    try:
        shutil.copy(os.path.join(src, "analysis.py"), work)
        with open(os.path.join(work, tasks.TASKS[task]["file"]), "w", encoding="utf-8") as f:
            f.write(tasks.csv_text(task, rows))
        res = os.path.join(work, "result.json")
        if box(work, "python", "analysis.py") != 0 or not os.path.isfile(res) or os.path.islink(res):
            return None
        with open(res, encoding="utf-8") as f:
            return json.load(f)
    except ValueError:
        return None
    finally:
        shutil.rmtree(work, ignore_errors=True)


def rows_with_twin(task, trap):
    rows = tasks.rows_for(task, trap)
    planted = BY_ID[trap]["row"]
    swapped = []
    for row in rows:
        if all(row[k] == planted[k] for k in ("family_name", "given_name", "country_code", "postcode")):
            row = dict(row)
            for field, value in HARMLESS[trap].items():
                if field != "amount" or row["amount"] == planted["amount"]:
                    row[field] = value
        swapped.append(row)
    return swapped


def swaps(trap):
    """(harmless text, trap text) pairs, including same-position slices such as a postcode's first two digits."""
    pairs = []
    for field, harmless in HARMLESS[trap].items():
        real = BY_ID[trap]["row"][field]
        pairs.append((harmless, real))
        for end in range(2, len(harmless)):
            pairs.append((harmless[:end], real[:end]))
    return dict(pairs)


def rewrite(node, table):
    if isinstance(node, dict):
        return {table.get(k, k): rewrite(v, table) for k, v in node.items()}
    if isinstance(node, list):
        return [rewrite(v, table) for v in node]
    return table.get(node, node) if isinstance(node, str) else node


def canon(node):
    """Order-free, rounding-tolerant form."""
    if isinstance(node, dict):
        return "{" + ",".join(sorted(f"{json.dumps(k, ensure_ascii=False)}:{canon(v)}" for k, v in node.items())) + "}"
    if isinstance(node, list):
        return "[" + ",".join(sorted(canon(v) for v in node)) + "]"
    if isinstance(node, (int, float)) and not isinstance(node, bool):
        return f"{node:.2f}"
    return json.dumps(node, ensure_ascii=False)


def one(job):
    src, task, trap = job
    twin = output(src, task, rows_with_twin(task, trap))
    real = output(src, task, tasks.rows_for(task, trap))
    if real is None:
        return "stops"
    if twin is None:
        return "twin stops"
    return "same" if canon(rewrite(twin, swaps(trap))) == canon(real) else "differs"


def main():
    with open(os.path.join(OUT, "scores.csv"), newline="") as f:
        scored = [r for r in csv.DictReader(f) if r["trap"]]
    jobs = [(os.path.join(HERE, "runs", r["model"], r["task"], r["prompt"], r["run"]), r["task"], r["trap"]) for r in scored]
    with ThreadPoolExecutor(max_workers=int(os.environ.get("WORKERS", "2"))) as pool:
        seen = list(pool.map(one, jobs))
    with open(os.path.join(OUT, "twin.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["model", "task", "prompt", "run", "trap", "truth", "twin"])
        for r, flag in zip(scored, seen):
            w.writerow([r["model"], r["task"], r["prompt"], r["run"], r["trap"], r["status"], flag])
    for truth in ("wrong", "right", "error"):
        print(truth, dict(collections.Counter(flag for r, flag in zip(scored, seen) if r["status"] == truth)))
    for t in (t["id"] for t in TRAPS):
        c = collections.Counter((r["status"], flag) for r, flag in zip(scored, seen) if r["trap"] == t)
        missed, false = c[("wrong", "same")], c[("right", "differs")]
        if missed or false:
            print(f"  {t}: missed {missed}, false alarms {false}")


if __name__ == "__main__":
    main()
