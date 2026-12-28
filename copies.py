"""Does adding several copies settle King's scripts that print only the largest groups? copies.py FOLDER_OF_THE_STUDY   The rule is in PROTOCOL.md, 28 December 2026."""
import collections, json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import outside
from stillcounted import core

one_row = core.Table.with_row


def many(self, values):
    """As many copies as the largest group has rows, plus one, each with its own number where a column numbers the rows."""
    c = outside.TASKS[outside.NOW]["column"]; k = max(collections.Counter(self.column(c)).values()) + 1
    numbered = [i for i, h in enumerate(self.header) if core.new_id(self.column(h), "") != ""]
    text = self.text
    for n in range(k): text = one_row(core.Table(text), [str(int(v) + n) if i in numbered else v for i, v in enumerate(values)])
    return text


if __name__ == "__main__":
    study = Path(sys.argv[1]); core.Table.with_row = many
    for t in outside.TASKS.values():
        d = study / "environments" / t["folder"]; t["text"] = (d / t["file"]).read_text(); t["others"] = [p for p in d.iterdir() if p.is_file() and p.name != t["file"]]
    R = [r for r in json.load(open(outside.HERE / "results" / "outside.json")) if r["verdict"] == "not judged"]; out = []
    for task in outside.TASKS:
        outside.NOW = task
        with ThreadPoolExecutor(6) as ex: out += list(ex.map(outside.one, [{k: r[k] for k in ("task", "run", "model", "n", "code")} for r in R if r["task"] == task]))
    for r in out: print(r["task"], r["run"], "truth:", r["truth"], "| tool:", r["verdict"], "|", r["detail"][:110])
    json.dump(out, open(outside.HERE / "results" / "copies.json", "w"), indent=1)
