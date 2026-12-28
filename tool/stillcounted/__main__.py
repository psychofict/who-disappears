"""stillcounted --input people.csv --output result.json -- python analysis.py"""
import argparse
import concurrent.futures
import functools
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from . import __version__
from .core import CHANGED, FINE, LOST, ROLES, STOPPED, UNKNOWN, YOURS, Table, examine, guess

LINES = [(LOST, "LOST, with no error"), (CHANGED, "WRONG, with no error"), (YOURS, "FOR YOU TO DECIDE: a value is blank on purpose"),
         (STOPPED, "stopped with an error"), (UNKNOWN, "not judged"), (FINE, "counted correctly")]


def runner(folder, given, wanted, command, seconds):
    """A function that puts a text in place of the input, in a fresh copy of the folder, and returns what the command wrote."""
    def run(text):
        with tempfile.TemporaryDirectory(prefix="stillcounted-") as tmp:
            work = Path(tmp) / "copy"
            shutil.copytree(folder, work, symlinks=True, ignore=shutil.ignore_patterns(".git", "__pycache__", "node_modules", ".venv", "venv"))
            (work / given).write_bytes(text.encode("utf-8"))
            (work / wanted).unlink(missing_ok=True)
            try:
                done = subprocess.run(command, cwd=work, capture_output=True, timeout=seconds)
            except subprocess.TimeoutExpired:
                return None
            if done.returncode != 0 or not (work / wanted).is_file():
                return None
            return (work / wanted).read_text(encoding="utf-8-sig")
    return run


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    cut = argv.index("--") if "--" in argv else len(argv)
    p = argparse.ArgumentParser(prog="stillcounted", usage="stillcounted --input FILE --output FILE [options] -- COMMAND ...",
                                description="Adds ordinary people to a copy of your data, runs your analysis, and reports who was lost.")
    p.add_argument("--input", required=True, help="the CSV your analysis reads, inside the folder")
    p.add_argument("--output", required=True, help="the CSV or JSON your analysis writes, inside the folder")
    p.add_argument("--folder", default=".", help="the folder to copy and run in (default: this one)")
    p.add_argument("--column", action="append", default=[], metavar="ROLE=NAME", help=f"name a column yourself; roles: {', '.join(ROLES)}")
    p.add_argument("--records", help="your own list of records, in the format of records.json")
    p.add_argument("--timeout", type=float, default=600, help="seconds allowed for one run (default: 600)")
    p.add_argument("--jobs", type=int, default=2, help="records checked at once (default: 2)")
    p.add_argument("--json", action="store_true", help="print the findings as JSON")
    p.add_argument("--version", action="version", version=__version__)
    a = p.parse_args(argv[:cut])
    command = argv[cut + 1:]
    if not command:
        p.error("say how to run your analysis after --, for example: -- python analysis.py")
    folder = Path(a.folder).resolve()
    paths = {n: (folder / getattr(a, n)).resolve() for n in ("input", "output")}
    for name, path in paths.items():
        if not path.is_relative_to(folder):
            p.error(f"--{name} must be inside {folder}, because the analysis runs in a copy of that folder")
    roles = dict(c.split("=", 1) for c in a.column if "=" in c)
    try:
        text = paths["input"].read_bytes().decode("utf-8")
        table = Table(text)
        if bad := [r for r in roles if r not in ROLES] + [n for n in roles.values() if n not in table.header]:
            p.error(f"not a role or a column: {', '.join(bad)}")
        records = json.loads(Path(a.records).read_text(encoding="utf-8")) if a.records else None
        stamp = paths["output"].stat().st_mtime_ns if paths["output"].exists() else None
        run = runner(folder, *(q.relative_to(folder) for q in paths.values()), command, a.timeout)
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, a.jobs)) as pool:
            found = examine(text, run, name=paths["output"].name, roles=roles, records=records, spread=pool.map)
    except (RuntimeError, ValueError, OSError) as e:
        print(f"stillcounted could not check this: {e}", file=sys.stderr)
        return 2
    if (paths["output"].stat().st_mtime_ns if paths["output"].exists() else None) != stamp:
        print("Warning: your own output file changed. The analysis writes to a fixed path, so this report cannot be trusted.", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps([{k: v for k, v in f.items() if k not in ("planted", "output")} for f in found], ensure_ascii=False, indent=1))
    else:
        used = ", ".join(f"{r} = {c}" for r, c in {**guess(table), **roles}.items())
        print(f"{len(found)} people added one at a time to a copy of {a.input}. Columns used: {used or 'none recognised'}.")
        for verdict, title in LINES:
            some = [f for f in found if f["verdict"] == verdict]
            if some:
                print(f"\n{title} ({len(some)})")
                for f in some:
                    print(f"  {f['who']}" + (f"\n      {f['detail']}" if f["detail"] and verdict != FINE else ""))
    return 1 if any(f["verdict"] in (LOST, CHANGED) for f in found) else 0


if __name__ == "__main__":
    sys.exit(main())
