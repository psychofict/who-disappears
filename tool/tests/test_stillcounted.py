import csv
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from stillcounted.__main__ import main
from stillcounted.core import RECORDS, ROLES, Table, build, examine, guess, plain_value

ROOT = Path(__file__).resolve().parents[1]
DATA = "id,surname,first_name,nationality,zip,fee\n" + "".join(
    f"{i},{s},{g},{c},{z},{a}\n" for i, (s, g, c, z, a) in enumerate(
        [("Smith", "Anna", "US", "94107", "10.50"), ("Dube", "Thabo", "ZA", "8001", "20.00"), ("Weber", "Jonas", "DE", "10115", "31.25"),
         ("Kim", "Minji", "KR", "16419", "7.00"), ("Lee", "Claire", "US", "60601", "9.00")], 1))


def rows(text):
    return list(csv.DictReader(io.StringIO(text)))


def by_country(text, keep=lambda r: True, code=lambda r: r["nationality"]):
    out = {}
    for r in filter(keep, rows(text)):
        c = out.setdefault(code(r), {"people": 0, "total": 0.0})
        c["people"] += 1
        c["total"] += float(r["fee"])
    return json.dumps(out)


def stops(run):
    """A script that raises an error writes nothing, which is what the command line sees."""
    def inner(text):
        try:
            return run(text)
        except ValueError:
            return None
    return inner


def verdicts(run, **k):
    return {f["id"]: f["verdict"] for f in examine(DATA, stops(run), **k)}


class Comparison(unittest.TestCase):
    def test_columns_are_recognised(self):
        self.assertEqual(guess(Table(DATA)), {"family": "surname", "given": "first_name", "country": "nationality", "postcode": "zip", "amount": "fee"})

    def test_correct_script_is_never_flagged(self):
        v = verdicts(by_country)
        self.assertEqual({k for k, x in v.items() if x not in ("fine", "stopped")}, set())
        self.assertEqual(v["decimal_comma"], "stopped")

    def test_person_dropped_as_missing_is_lost(self):
        v = verdicts(lambda t: by_country(t, keep=lambda r: r["nationality"] != "NA"))
        self.assertEqual([k for k, x in v.items() if x == "lost"], ["na_country"])

    def test_postcode_that_loses_its_zero_is_changed(self):
        v = verdicts(lambda t: json.dumps([{"who": r["surname"], "zip": r["zip"].lstrip("0"), "fee": float(r["fee"].replace(",", ""))} for r in rows(t)]))
        self.assertEqual((v["seoul_postcode"], v["pretoria_postcode"]), ("changed", "changed"))
        self.assertEqual(v["na_country"], "fine")          # the result shows no country, but the person is in it
        self.assertIn(v["decimal_comma"], ("changed", "lost"))

    def test_blank_on_purpose_is_left_to_the_user(self):
        v = verdicts(lambda t: by_country(t, code=lambda r: r["nationality"] + ("" if r["surname"] else " (no surname)")))
        self.assertEqual(v["one_name"], "your call")

    def test_blank_that_loses_the_person_is_lost(self):
        self.assertEqual(verdicts(lambda t: by_country(t, keep=lambda r: r["surname"]))["one_name"], "lost")

    def test_name_inside_a_longer_text(self):
        v = verdicts(lambda t: json.dumps([f"{r['surname']}, {r['first_name']}" for r in rows(t)]))
        self.assertEqual({v[k] for k in ("na_capitals", "particle", "one_letter", "hangul")}, {"fine"})

    def test_csv_output(self):
        def run(text):
            return "country,n\n" + "".join(f"{c},{x['people']}\n" for c, x in json.loads(by_country(text, keep=lambda r: r["nationality"] != "NA")).items())
        self.assertEqual(verdicts(run, name="out.csv")["na_country"], "lost")

    def test_postcode_in_a_semicolon_csv_output(self):
        def run(text, change=lambda z: z):
            return "zip;n\n" + "".join(f"{change(r['zip'])};1\n" for r in rows(text))
        self.assertEqual(verdicts(run, name="out.csv")["seoul_postcode"], "fine")
        self.assertEqual(verdicts(lambda t: run(t, lambda z: z.lstrip("0")), name="out.csv")["seoul_postcode"], "changed")

    def test_random_result_is_refused(self):
        seen = iter(range(1000))
        with self.assertRaises(RuntimeError):
            examine(DATA, lambda t: json.dumps({"n": next(seen)}))

    def test_script_that_fails_on_own_file_is_refused(self):
        with self.assertRaises(RuntimeError):
            examine(DATA, lambda t: None)

    def test_script_that_refuses_every_new_person_is_not_judged(self):
        self.assertEqual(set(verdicts(lambda t: json.dumps(len(rows(t))) if len(rows(t)) == 5 else None).values()), {"not judged"})


class Twin(unittest.TestCase):
    def test_plain_postcode_shares_no_first_digits_with_the_file(self):
        taken = [f"{h}001" for h in range(20, 100)]
        plain = plain_value("postcode", "0002", taken, "2001")
        self.assertNotIn(plain[:2], {t[:2] for t in taken})
        self.assertEqual(len(plain), 4)

    def test_twin_differs_only_in_the_special_value(self):
        table = Table(DATA)
        for record in RECORDS:
            row, twin, swaps = build(table, guess(table), record)
            self.assertEqual(sum(a != b for a, b in zip(row, twin)), len(swaps), record["id"])

    def test_own_rows_stay_exactly_as_written(self):
        text = DATA.replace("Smith", '"Smith"').replace("\n", "\r\n")
        table = Table(text)
        new = table.with_row(build(table, guess(table), RECORDS[0])[0]).splitlines(keepends=True)
        self.assertEqual([x for x in new if x in text.splitlines(keepends=True)], text.splitlines(keepends=True))
        self.assertEqual(len(new), 7)

    def test_value_already_in_the_file_is_not_judged(self):
        text = DATA + "6,Shikongo,Tangeni,NA,10005,5.00\n"
        found = {f["id"]: f for f in examine(text, stops(by_country))}
        self.assertEqual((found["na_country"]["verdict"], found["na_country"]["detail"]), ("not judged", "your file already holds this value"))

    def test_every_record_has_a_source_and_known_roles(self):
        for r in RECORDS:
            self.assertTrue(r["sources"] and set(r["person"]) | set(r["special"]) <= set(ROLES), r["id"])


SCRIPT = """import csv, json
n = {}
for r in csv.DictReader(open("in.csv", encoding="utf-8")):
    if r["nationality"] not in ("", "NA"):
        n[r["nationality"]] = n.get(r["nationality"], 0) + 1
json.dump(n, open("out.json", "w"))
"""


class Command(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        (self.folder / "in.csv").write_text(DATA)
        (self.folder / "job.py").write_text(SCRIPT)

    def call(self, *extra, script="job.py"):
        return subprocess.run([sys.executable, "-m", "stillcounted", "--folder", str(self.folder), "--input", "in.csv", "--output", "out.json", *extra,
                               "--", sys.executable, script], cwd=ROOT, capture_output=True, text=True)

    def test_report_names_who_was_lost_and_leaves_the_folder_alone(self):
        done = self.call()
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("LOST, with no error (1)\n  Someone in Namibia", done.stdout)
        self.assertEqual((self.folder / "in.csv").read_text(), DATA)
        self.assertEqual(sorted(p.name for p in self.folder.iterdir()), ["in.csv", "job.py"])

    def test_json_report(self):
        self.assertEqual({f["id"] for f in json.loads(self.call("--json").stdout)}, {r["id"] for r in RECORDS})

    def test_script_with_a_fixed_path_is_caught(self):
        (self.folder / "out.json").write_text("{}")
        (self.folder / "fixed.py").write_text(SCRIPT.replace('"out.json"', repr(str(self.folder / "out.json"))))
        self.assertEqual(self.call(script="fixed.py").returncode, 2)

    def test_input_outside_the_folder_is_refused(self):
        with self.assertRaises(SystemExit), open("/dev/null", "w") as quiet:
            sys.stderr, old = quiet, sys.stderr
            try:
                main(["--folder", str(self.folder), "--input", "../x.csv", "--output", "o.json", "--", "true"])
            finally:
                sys.stderr = old


if __name__ == "__main__":
    unittest.main()
