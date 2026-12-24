"""Rebuild each sandbox folder from the downloaded records and run inside.py and loaders.R there.
usage: VENV=... RENV=... WORKROOT=... python3 -I published/run_tests.py  (fetch.py downloads the records first)"""
import glob
import os
import shutil
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VENV, RENV, WORKROOT = os.environ["VENV"], os.environ["RENV"], os.environ["WORKROOT"]


def one(pattern, record):
    found = sorted(glob.glob(os.path.join(HERE, "downloads", str(record), "unpacked", "**", pattern), recursive=True))
    return found[0]


def run(label, files, venv, *command):
    work = tempfile.mkdtemp(dir=WORKROOT)
    for source, name in files:
        os.makedirs(os.path.dirname(os.path.join(work, name)), exist_ok=True)
        shutil.copy(source, os.path.join(work, name))
    r = subprocess.run([os.path.join(ROOT, "sandbox.sh"), venv, work, *command], capture_output=True, text=True, timeout=120)
    print(f"== {label}")
    print(r.stdout.strip() or r.stderr.strip()[-600:])
    shutil.rmtree(work)


INSIDE = (os.path.join(HERE, "inside.py"), "inside.py")
PY = os.path.join(VENV, "bin", "python")
run("C18 surname filter", [INSIDE, (one("name_lists.py", 23918638), "name_lists.py")], VENV, PY, "-I", "inside.py", "names")
run("B08 patent postcodes", [INSIDE, (one("01_02_prepare_observations.py", 23981846), "prepare.py")], VENV, PY, "-I", "inside.py", "patents")
run("A08 load step", [INSIDE, (one("01_AllCause_Core.ipynb", 25406986), "core.ipynb"),
                      (one("GBD_GCC_HighTemperature_1990_2023_Main_65plus.csv", 25406986), "data.csv")],
    VENV, PY, "-I", "inside.py", "gulf")
run("C22 author filter", [INSIDE, (one("publications.py", 23599198), "publications.py"),
                          (one("exclude_names.json", 23599198), "data/exclude_names.json"),
                          (one("inspire.json", 23599198), "data/inspire.json")], VENV, PY, "-I", "inside.py", "authors")
run("A07 and A11 number parsing", [INSIDE], VENV, PY, "-I", "inside.py", "trade")
run("R loaders on their own", [(os.path.join(HERE, "loaders.R"), "loaders.R")], RENV, os.path.join(RENV, "bin", "Rscript"), "--vanilla", "loaders.R")
