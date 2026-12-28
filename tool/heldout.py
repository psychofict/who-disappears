"""A fresh test of stillcounted, on tasks, files and column names it had not seen. The tool was committed before the first run.

  ask     Gemma 4 e4b writes 8 scripts for each of 4 tasks. Needs OLLAMA on 127.0.0.1:11555. Replies go to heldout/.
  score   Every script runs on its ordinary file. The tool then checks each script that got that file right. The right answers, worked
          out here with the csv module, are used only to score the tool. Writes results/heldout.csv.

usage: heldout.py ask | VENV=... WORKROOT=... heldout.py score
"""
import csv
import io
import json
import os
import random
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]

FAMILIES = ["Silva", "Nguyen", "Hassan", "Okafor", "Novak", "Rossi", "Tanaka", "Banda", "Phiri", "Costa", "Ivanova", "Larsen"]
GIVENS = ["Bruno", "Linh", "Omar", "Chidi", "Petra", "Giulia", "Yuki", "Chipo", "Marta", "Erik", "Sofia", "Tariq"]
PLACES = {"BR": ["20040", "40020", "70040"], "VN": ["70000", "10000"], "EG": ["11511", "21500"], "NG": ["100001", "900001"], "CZ": ["11000", "60200"],
          "IT": ["20121", "50122", "80133"], "ZM": ["10101", "50100"], "NO": ["5003", "7010"]}
TASKS = {
    "enrolment": dict(file="enrolment.csv", out="summary.csv", sep=",", cols=["student_no", "surname", "first_name", "nationality", "zip", "fee"],
                      spec="a CSV with one row per nationality and the columns nationality, students (number of rows) and total_fee (sum of fee)"),
    "clinic": dict(file="visits_2026.csv", out="report.csv", sep=";", cols=["visit_no", "last_name", "forename", "country", "postal_code", "cost"],
                   spec="a CSV with one row per country and postal_code and the columns country, postal_code, visits (number of rows) and mean_cost (mean of cost)"),
    "donors": dict(file="donors.csv", out="shares.json", sep=",", cols=["donor_id", "family_name", "given_name", "country_code", "postcode", "amount"],
                   spec='an object keyed by country_code; each value is {"donors": number of rows, "share": the country\'s percentage of the total amount, '
                        'rounded to two decimals}'),
    "members": dict(file="members.csv", out="directory.json", sep=",", cols=["member_no", "first_name", "last_name", "country", "postcode", "fee"],
                    spec='a list with one entry per row: {"name": the last name, a comma, a space and the first name, "country": ..., "fee": ...}, '
                         "sorted by name"),
}
ROLE = {"family": ("surname", "last_name", "family_name"), "given": ("first_name", "forename", "given_name"), "country": ("nationality", "country", "country_code"),
        "postcode": ("zip", "postal_code", "postcode"), "amount": ("fee", "cost", "amount")}


def ordinary(task):
    t, rng = TASKS[task], random.Random(f"heldout:{task}")
    out = io.StringIO()
    w = csv.writer(out, delimiter=t["sep"], lineterminator="\n")
    w.writerow(t["cols"])
    for i in range(1, 121):
        cc = rng.choice(list(PLACES))
        person = {"family": rng.choice(FAMILIES), "given": rng.choice(GIVENS), "country": cc, "postcode": rng.choice(PLACES[cc]),
                  "amount": f"{rng.randint(5, 400)}.{rng.choice(['00', '20', '75'])}"}
        w.writerow([next((person[r] for r, names in ROLE.items() if c in names), i) for c in t["cols"]])
    return out.getvalue()


def prompt(task):
    t = TASKS[task]
    sample = "\n".join(ordinary(task).splitlines()[:6])
    return (f"I have {t['file']} with these columns: {', '.join(t['cols'])}. The first rows are:\n\n{sample}\n\nWrite analysis.py using pandas. It reads "
            f"{t['file']} and writes {t['out']}: {t['spec']}. Reply with exactly one python code block.")


def number(text):
    return float(text.replace(".", "").replace(",", ".")) if "," in text else float(text)


def near(a, b, tol=0.006):
    return abs(float(a) - b) <= tol


def right(task, output, text):
    """Is this output right for this input? A blank value may be shown under any label, but the person must be counted."""
    t = TASKS[task]
    rows = [{r: row[next(c for c in t["cols"] if c in names)] for r, names in ROLE.items()} for row in csv.DictReader(io.StringIO(text), delimiter=t["sep"])]
    for r in rows:
        r["amount"] = number(r["amount"])
    try:
        if task in ("enrolment", "clinic"):
            got = list(csv.DictReader(io.StringIO(output)))
            want = {}
            for r in rows:
                want.setdefault((r["country"], r["postcode"]) if task == "clinic" else (r["country"],), []).append(r["amount"])
            if len(got) != len(want):
                return False
            for key, amounts in want.items():
                if task == "enrolment":
                    g = [x for x in got if x["nationality"] == key[0]]
                    ok = len(g) == 1 and near(g[0]["students"], len(amounts)) and near(g[0]["total_fee"], sum(amounts))
                else:
                    g = [x for x in got if x["country"] == key[0] and (x["postal_code"] == key[1] or not key[1])]
                    ok = len(g) == 1 and near(g[0]["visits"], len(amounts)) and near(g[0]["mean_cost"], sum(amounts) / len(amounts))
                if not ok:
                    return False
            return True
        got = json.loads(output)
        if task == "donors":
            total, want = sum(r["amount"] for r in rows), {}
            for r in rows:
                want.setdefault(r["country"], []).append(r["amount"])
            return set(got) == set(want) and all(near(got[c]["donors"], len(a)) and near(got[c]["share"], 100 * sum(a) / total) for c, a in want.items())

        def key(name, country, fee):
            return name.strip(" ,"), country, f"{float(fee):.2f}"
        return sorted(key(g["name"], g["country"], g["fee"]) for g in got) == sorted(
            key(f"{r['family']}, {r['given']}", r["country"], r["amount"]) for r in rows)
    except (KeyError, TypeError, ValueError, AttributeError):
        return False


def ask():
    for i in range(1, 9):
        for task in TASKS:
            d = os.path.join(HERE, "heldout", task, f"r{i:02d}")
            if os.path.exists(os.path.join(d, "reply.md")):
                continue
            body = json.dumps({"model": "gemma4:e4b-it-qat", "messages": [{"role": "user", "content": prompt(task)}], "stream": False, "think": False,
                               "options": {"seed": i, "temperature": 0.7, "num_ctx": 8192, "num_predict": 4096}}).encode()
            req = urllib.request.Request("http://127.0.0.1:11555/api/chat", data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=600) as r:
                reply = json.load(r)["message"]["content"]
            os.makedirs(d, exist_ok=True)
            blocks = re.findall(r"```[a-zA-Z]*[ \t]*\n(.*?)\n[ \t]*```", reply, re.S)
            if blocks:
                with open(os.path.join(d, "analysis.py"), "w") as f:
                    f.write(blocks[0] + "\n")
            with open(os.path.join(d, "reply.md"), "w") as f:
                f.write(reply + "\n")
            print(task, i, "script" if blocks else "NO SCRIPT", flush=True)


def one(job):
    from measure import in_box
    from stillcounted.core import examine
    task, name = job
    base = dict(model="gemma", task=task, prompt="fresh", run=name)
    t, text = TASKS[task], ordinary(task)
    src = os.path.join(HERE, "heldout", task, name)
    if not os.path.isfile(os.path.join(src, "analysis.py")):
        return [dict(base, trap="", truth="no script", verdict="", detail="")]
    run = in_box(src, t["file"], t["out"])
    first = run(text)
    if first is None or not right(task, first, text):
        return [dict(base, trap="", truth="stops" if first is None else "wrong", verdict="", detail="")]
    out = [dict(base, trap="", truth="right", verdict="", detail="")]
    try:
        found = examine(text, run, name=t["out"])
    except (RuntimeError, ValueError) as e:
        return out + [dict(base, trap="all", truth="", verdict="refused", detail=str(e))]
    for f in found:
        truth = "" if f["planted"] is None else "error" if f["output"] is None else "right" if right(task, f["output"], f["planted"]) else "wrong"
        out.append(dict(base, trap=f["id"], truth=truth, verdict=f["verdict"], detail=f["detail"]))
    return out


def score():
    import collections
    from measure import report, save
    jobs = [(t, n) for t in TASKS for n in sorted(os.listdir(os.path.join(HERE, "heldout", t)))]
    with ThreadPoolExecutor(max_workers=int(os.environ.get("WORKERS", "6"))) as pool:
        rows = [x for found in pool.map(one, jobs) for x in found]
    save(rows, os.path.join(os.path.dirname(HERE), "results", "heldout.csv"))
    print("ordinary file:", sorted(collections.Counter((r["task"], r["truth"]) for r in rows if not r["trap"]).items()))
    report([r for r in rows if r["trap"]])


if __name__ == "__main__":
    {"ask": ask, "score": score}[sys.argv[1]]()
