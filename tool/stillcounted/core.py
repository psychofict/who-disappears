"""The comparison. It never knows the right answer: it compares each record with a twin that differs in one value.

examine(text, run) takes the input file as text and a function that runs the analysis on a text and returns what it wrote, or None
when it stopped. For each record it adds the record, then the same row with only the special value made plain, and compares.
"""
import collections
import csv
import io
import json
import re
from pathlib import Path

RECORDS = json.loads((Path(__file__).parent / "records.json").read_text(encoding="utf-8"))
ROLES = {
    "family": r"family|surname|last.?name",
    "given": r"given|first.?name|forename",
    "country": r"country|nation(ality)?$|^cc$|iso.?2|iso.?code",
    "postcode": r"post.?code|postal|^zip|zip.?code|^plz$",
    "amount": r"amount|price|cost|paid|spend|income|salary|fee$",
}
PLAIN = {"family": ["Qaro", "Zubek", "Wexil"], "given": ["Nori", "Ulvi", "Jexa"],
         "country": ["GH", "PE", "LK", "UY", "BW"]}
FINE, LOST, CHANGED, STOPPED, YOURS, UNKNOWN = "fine", "lost", "changed", "stopped", "your call", "not judged"


def delimiter_of(text):
    try:
        return csv.Sniffer().sniff(text.split("\n", 1)[0], ",;\t|").delimiter
    except csv.Error:
        return ","


class Table:
    """A CSV kept as its own text, so that every existing row stays exactly as it was written."""

    def __init__(self, text):
        self.text = text
        self.delimiter = delimiter_of(text)
        reader = csv.reader(io.StringIO(text), delimiter=self.delimiter)
        self.header = [h.lstrip("\ufeff") for h in next(reader)]
        self.rows, self.ends = [], []
        for row in reader:
            if len(row) == len(self.header):
                self.rows.append(row)
                self.ends.append(reader.line_num)
        if len(self.rows) < 3:
            raise ValueError("the input needs a header and at least three complete rows")

    def column(self, name):
        i = self.header.index(name)
        return [r[i] for r in self.rows]

    def template(self):
        """An existing complete row near the middle: its other columns hold values the script already accepts."""
        order = sorted(range(len(self.rows)), key=lambda i: abs(i - len(self.rows) // 2))
        return next((i for i in order if all(self.rows[i])), order[0])

    def with_row(self, values):
        """The text with one more row, after the template row."""
        out = io.StringIO()
        csv.writer(out, delimiter=self.delimiter, lineterminator="\n").writerow(values)
        lines = self.text.splitlines(keepends=True)
        at = self.ends[self.template()]
        end = "\r\n" if lines[0].endswith("\r\n") else "\n"
        if not lines[at - 1].endswith("\n"):
            lines[at - 1] += end
        return "".join(lines[:at]) + out.getvalue().rstrip("\n") + end + "".join(lines[at:])


def guess(table):
    """Which column plays which part, from its name. The caller can overrule any of it."""
    found = {}
    for role, pattern in ROLES.items():
        found[role] = next((h for h in table.header if re.search(pattern, h, re.I) and h not in found.values()), None)
    return {k: v for k, v in found.items() if v}


def new_id(values, own):
    """A fresh value for a column that numbers the rows; other columns keep what the template row has."""
    if len(set(values)) == len(values) and all(re.fullmatch(r"\d+", v) for v in values):
        return str(max(map(int, values)) + 1)
    return own


def plain_value(role, special, taken, own):
    """A harmless value that occurs nowhere in the column, nor do its first digits, so it can be recognised in the output."""
    if role == "postcode":
        width = len(special) or len(own) or 5
        heads = {v[:2] for v in taken}
        tail = (special[2:] or "00000000")[:width - 2].ljust(width - 2, "0")
        return next((h + tail for h in map(str, range(99, 9, -1)) if h not in heads), None)
    if role == "amount":
        return re.sub(r"[.,](?=\d{3}\b)", "", special).replace(",", ".")
    return next((v for v in PLAIN[role] if v not in taken), None)


def build(table, roles, record):
    """(values with the record, values with its twin, {role: (plain, special)}), or a sentence saying why it does not apply."""
    base = table.rows[table.template()]
    special = record["special"]
    if not set(special) <= set(roles):
        missing = ", ".join(sorted(set(special) - set(roles)))
        return f"no {missing} column in this file"
    codes = [v for v in table.column(roles["country"]) if v] if "country" in roles else []
    two_letters = sum(bool(re.fullmatch(r"[A-Z]{2}", v)) for v in codes) >= 0.8 * len(codes) if codes else False
    if "country" in special and not two_letters:
        return "the country column does not hold two-letter codes"
    if "amount" in special and not all(re.fullmatch(r"-?\d+(\.\d+)?", v) for v in table.column(roles["amount"]) if v):
        return "the amount column is not written in plain decimals"
    row = [new_id(table.column(h), base[i]) for i, h in enumerate(table.header)]
    for role, value in {**record["person"], **special}.items():
        if role in roles and not (role == "country" and not two_letters):
            row[table.header.index(roles[role])] = value
    twin, swaps = list(row), {}
    for role, value in special.items():
        taken = table.column(roles[role])
        if value in taken and not (role == "amount" or (role in ("family", "given") and len(special) > 1)):
            return "your file already holds this value" if value else "your file already has rows with this left blank"
        plain = plain_value(role, value, taken, base[table.header.index(roles[role])])
        if plain is None:
            return "no harmless value left to compare with"
        twin[table.header.index(roles[role])] = plain
        swaps[role] = (plain, value)
    return row, twin, swaps


# ---------------------------------------------------------------- comparing two results

def parse(text, name=""):
    """JSON as it is; a CSV as a list of rows. Anything else, or a broken file, raises ValueError."""
    if not name.lower().endswith((".csv", ".tsv")):
        return json.loads(text)
    rows = list(csv.reader(io.StringIO(text), delimiter=delimiter_of(text)))
    if not rows:
        raise ValueError("empty")

    def cell(v):
        return float(v) if re.fullmatch(r"-?(0|[1-9]\d*)(\.\d+)?", v) else v
    return [{h: cell(v) for h, v in zip(rows[0], r)} for r in rows[1:]]


def rename(node, swaps):
    """The twin's result as it should look for the record: the plain value replaced by the special one wherever it is written."""
    whole, inside = {}, []
    for role, (plain, special) in swaps.items():
        if role == "amount":
            continue
        for change in (str, str.upper, str.lower, str.title):
            whole.setdefault(change(plain), change(special))   # as written comes first
            inside.append((re.compile(rf"(?<!\w){re.escape(change(plain))}(?!\w)"), change(special)))
        if role == "postcode":
            for n in range(2, len(plain)):
                whole[plain[:n]] = special[:n]

    def text(s):
        if s in whole:
            return whole[s]
        for pattern, special in inside:
            s = pattern.sub(special, s)
        return s.strip() if any(not v for _, v in swaps.values()) else s

    def walk(n):
        if isinstance(n, dict):
            return {text(k): walk(v) for k, v in n.items()}
        if isinstance(n, list):
            return [walk(v) for v in n]
        if isinstance(n, str):
            return text(n)
        if isinstance(n, (int, float)) and not isinstance(n, bool) and n == n and abs(n) < 1e15 and n == int(n):
            return whole.get(str(int(n)), n)               # a postcode written as a number
        return n
    return walk(node)


def canon(node):
    """The same result in any order, to the nearest hundredth."""
    if isinstance(node, dict):
        return "{" + ",".join(sorted(f"{json.dumps(k, ensure_ascii=False)}:{canon(v)}" for k, v in node.items())) + "}"
    if isinstance(node, list):
        return "[" + ",".join(sorted(canon(v) for v in node)) + "]"
    if isinstance(node, (int, float)) and not isinstance(node, bool):
        return f"{node:.2f}"
    return json.dumps(node, ensure_ascii=False)


def leaves(node, key=False):
    """Every label and value in a result, with how often each occurs."""
    c = collections.Counter()
    if isinstance(node, dict):
        for k, v in node.items():
            c[("label", k)] += 1
            c += leaves(v)
    elif isinstance(node, list):
        for v in node:
            c += leaves(v)
    else:
        c[("value", canon(node))] += 1
    return c


def judge(before, twin, real, swaps, person):
    """before: the result without any added row. twin: with the plain row, already renamed. real: with the record."""
    if canon(twin) == canon(real):
        return FINE, ""
    was, expected, got = leaves(before), leaves(twin), leaves(real)
    gained, wanted = got - was, expected - was
    names = {json.dumps(v, ensure_ascii=False) for v in person.values() if v}
    arrived = [v for (kind, v), n in (gained & wanted).items()
               if kind == "value" and (v in names or re.fullmatch(r"-?\d+\.\d\d", v) and float(v) != 0)]
    hurt = (was - got) - (was - expected)                    # labels and numbers of other people that this record disturbed
    missing = ", ".join(v.strip('"') for (_, v) in list(wanted - gained)[:4])
    if not arrived:
        return LOST, f"expected and absent: {missing}" if missing else "nothing of this person reached the result"
    if hurt:
        return CHANGED, f"other entries changed too, for example {next(iter(hurt))[1]}"
    if all(special == "" for _, special in swaps.values()):
        shown = ", ".join(v.strip('"') or "blank" for (_, v) in list(gained - wanted)[:3])
        return YOURS, f"in the result, but the blank changed something: expected {missing.strip(' ,') or 'a blank'}, got {shown or 'nothing'}"
    return CHANGED, f"expected and absent: {missing}"


def examine(text, run, name="result.json", roles=None, records=None, spread=map):
    """One finding per record: {id, who, verdict, detail, planted, output}. `run(text)` returns the output text, or None if it stopped."""
    table = Table(text)
    roles = {**guess(table), **(roles or {})}
    first, second = run(text), run(text)
    if first is None:
        raise RuntimeError("the analysis stops, or writes no result, on your own file")
    before = parse(first, name)
    if canon(before) != canon(parse(second, name)):
        raise RuntimeError("two runs on the same file give different results, so a comparison means nothing; fix the random seed first")

    def one(record):
        out = {"id": record["id"], "who": record["who"], "sources": record["sources"], "planted": None, "output": None}
        made = build(table, roles, record)
        if isinstance(made, str):
            return {**out, "verdict": UNKNOWN, "detail": made}
        row, plain, swaps = made
        out["planted"] = table.with_row(row)
        real, twin = run(out["planted"]), run(table.with_row(plain))
        out["output"] = real
        try:
            twin = parse(twin, name) if twin is not None else None
        except ValueError:
            twin = None
        if twin is None:
            return {**out, "verdict": UNKNOWN, "detail": "the analysis also stops on an ordinary extra person"}
        if canon(twin) == canon(before):
            return {**out, "verdict": UNKNOWN, "detail": "an ordinary extra person changes nothing in this result, so a loss could not be seen"}
        if real is None:
            return {**out, "verdict": STOPPED, "detail": "an error, which is safe: nobody goes missing unnoticed"}
        try:
            real = parse(real, name)
        except ValueError:
            return {**out, "verdict": STOPPED, "detail": "the result is not a readable file"}
        verdict, detail = judge(before, rename(twin, swaps), real, swaps, {**record["person"], **record["special"]})
        return {**out, "verdict": verdict, "detail": detail}
    return list(spread(one, records or RECORDS))
