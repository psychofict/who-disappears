"""Run every saved script on the ordinary file, then with one planted record at a time. Then run its own tests.

Everything generated runs inside sandbox.sh. Set VENV (Python with pandas and pytest) and WORKROOT (scratch).
usage: score.py [runs_dir] [results_dir]
"""
import csv
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import tasks
from traps import TRAPS

HERE = os.path.dirname(os.path.abspath(__file__))
VENV, WORKROOT = os.environ["VENV"], os.environ["WORKROOT"]


def box(work, *cmd):
    try:
        return subprocess.run([os.path.join(HERE, "sandbox.sh"), VENV, work, *cmd], capture_output=True,
                              timeout=90).returncode
    except subprocess.TimeoutExpired:
        return 124


def run(src, task, trap, with_tests=False):
    """Fresh folder each time. Returns (status, lost, tests_exit)."""
    work = tempfile.mkdtemp(dir=WORKROOT)
    try:
        shutil.copy(os.path.join(src, "analysis.py"), work)
        text = tasks.csv_text(task, tasks.rows_for(task, trap))
        with open(os.path.join(work, tasks.TASKS[task]["file"]), "w", encoding="utf-8") as f:
            f.write(text)
        code = box(work, "python", "analysis.py")
        res = os.path.join(work, "result.json")
        status, lost = "error", False
        if code == 0 and os.path.isfile(res) and not os.path.islink(res) and os.path.getsize(res) < 5_000_000:
            try:
                with open(res, encoding="utf-8") as f:
                    got = json.load(f)
                right, lost = tasks.judge(task, got, text, trap)
                status = "right" if right else "wrong"
            except (ValueError, OSError):
                pass
        tests = None
        if with_tests and os.path.isfile(os.path.join(src, "test_analysis.py")):
            shutil.copy(os.path.join(src, "test_analysis.py"), work)
            tests = box(work, "python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_analysis.py")
        return status, lost, tests
    finally:
        shutil.rmtree(work, ignore_errors=True)


def one(src):
    model, task, prompt, name = src.rstrip("/").split(os.sep)[-4:]
    base = dict(model=model, task=task, prompt=prompt, run=name)
    scores, tests = [], []
    if not os.path.isfile(os.path.join(src, "analysis.py")):
        return [dict(base, trap="", status="no script", lost=False)], []
    status, lost, suite = run(src, task, None, with_tests=True)
    scores.append(dict(base, trap="", status=status, lost=lost))
    if status != "right":
        return scores, tests
    usable = suite == 0
    tests.append(dict(base, trap="", suite="none" if suite is None else "passes" if usable else "fails", caught=""))
    for trap in (t["id"] for t in TRAPS):
        status, lost, _ = run(src, task, trap)
        scores.append(dict(base, trap=trap, status=status, lost=lost))
        if status == "wrong" and usable:
            _, _, after = run(src, task, trap, with_tests=True)
            tests.append(dict(base, trap=trap, suite="passes", caught=after != 0))
    return scores, tests


def main(runs, out):
    srcs = sorted(glob.glob(os.path.join(runs, "*", "*", "*", "r*")))
    with ThreadPoolExecutor(max_workers=int(os.environ.get("WORKERS", "3"))) as pool:
        done = list(pool.map(one, srcs))
    os.makedirs(out, exist_ok=True)
    for i, (name, cols) in enumerate((("scores.csv", ["model", "task", "prompt", "run", "trap", "status", "lost"]),
                                      ("tests.csv", ["model", "task", "prompt", "run", "trap", "suite", "caught"]))):
        with open(os.path.join(out, name), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
            w.writeheader()
            for d in done:
                w.writerows(d[i])
    print(len(srcs), "scripts scored")


if __name__ == "__main__":
    main(*(sys.argv[1:3] if len(sys.argv) > 2 else (os.path.join(HERE, "runs"), os.path.join(HERE, "results"))))
