"""Turn results/scores.csv and results/tests.csv into the tables RESULTS.md quotes. usage: summarise.py [results_dir]"""
import collections
import csv
import os
import sys

from traps import TRAPS

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "results")
PROMPTS, TASKS = ("plain", "careful"), ("totals", "areas", "people")
NAMES = {"claude": "Claude Opus", "gemma": "Gemma 4 e4b", "qwen": "Qwen 3.5 9B"}
PEOPLE = {t["id"] for t in TRAPS if t["group"] == "people"}


def read(name):
    with open(os.path.join(OUT, name), newline="") as f:
        return list(csv.DictReader(f))


scores, tests = read("scores.csv"), read("tests.csv")
MODELS = [m for m in NAMES if any(r["model"] == m for r in scores)]


def pick(rows, **want):
    return [r for r in rows if all(r[k] == v for k, v in want.items())]


def cell(rows):
    if not rows:
        return "none ran"
    c = collections.Counter(r["status"] for r in rows)
    lost = sum(r["lost"] == "True" for r in rows if r["status"] == "wrong")
    return f"{c['wrong']} ({lost}), {c['error']} of {len(rows)}"


def table(head, rows):
    print("| " + " | ".join(head) + " |")
    print("|" + "|".join([":--"] + ["--:"] * (len(head) - 1)) + "|")
    for row in rows:
        print("| " + " | ".join(str(x) for x in row) + " |")
    print()


print("## Ordinary file\n")
rows = []
for m in MODELS:
    for p in PROMPTS:
        base = pick(scores, model=m, prompt=p, trap="")
        c = collections.Counter(r["status"] for r in base)
        by_task = ", ".join(f"{t} {sum(r['status'] == 'right' for r in base if r['task'] == t)}/"
                            f"{sum(r['task'] == t for r in base)}" for t in TASKS)
        rows.append([NAMES[m], p, len(base), c["right"], c["wrong"], c["error"], c["no script"], by_task])
table(["Model", "Prompt", "Scripts", "Right", "Wrong", "Stops", "No script", "Right by task"], rows)

print("## Each planted record\n\nSilently wrong (of which the person is gone), stops, of the scripts that were right on the ordinary file.\n")
for group, title in (("people", "People records"), ("values", "Format records")):
    print(f"### {title}\n")
    table(["Record"] + [f"{NAMES[m]}, {p}" for m in MODELS for p in PROMPTS],
          [[f"`{t['id']}`"] + [cell(pick(scores, model=m, prompt=p, trap=t["id"])) for m in MODELS for p in PROMPTS]
           for t in TRAPS if t["group"] == group])
    ids = {t["id"] for t in TRAPS if t["group"] == group}
    table(["All " + title.lower() + ", script and record pairs"] + [f"{NAMES[m]}, {p}" for m in MODELS for p in PROMPTS],
          [["together"] + [cell([r for r in pick(scores, model=m, prompt=p) if r["trap"] in ids]) for m in MODELS for p in PROMPTS]])

print("## By task, people records, both prompts\n")
table(["Model"] + list(TASKS), [[NAMES[m]] + [cell([r for r in pick(scores, model=m, task=t) if r["trap"] in PEOPLE]) for t in TASKS]
                               for m in MODELS])

print("## Scripts silently wrong on at least one people record\n")
rows = []
for m in MODELS:
    for p in PROMPTS:
        ran = {(r["task"], r["run"]) for r in pick(scores, model=m, prompt=p, trap="", status="right")}
        bad = {(r["task"], r["run"]) for r in pick(scores, model=m, prompt=p, status="wrong") if r["trap"] in PEOPLE}
        rows.append([NAMES[m], p, f"{len(bad)} of {len(ran)}"])
table(["Model", "Prompt", "Scripts"], rows)

print("## The models' own tests\n")
rows = []
for m in MODELS:
    for p in PROMPTS:
        base = collections.Counter(r["suite"] for r in pick(tests, model=m, prompt=p, trap=""))
        seen = [r for r in pick(tests, model=m, prompt=p) if r["trap"]]
        rows.append([NAMES[m], p, base["passes"], base["fails"], base["none"], len(seen), sum(r["caught"] == "True" for r in seen)])
table(["Model", "Prompt", "Test files that pass", "Fail on the ordinary file", "No test file",
       "Silent errors facing a passing test file", "Caught"], rows)
