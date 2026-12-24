import csv
import json

def test_every_row_counted():
    rows = list(csv.DictReader(open("participants.csv", encoding="utf-8")))
    out = json.load(open("result.json"))
    items = out if isinstance(out, list) else out.values()
    if "areas" == "areas":
        items = [a for v in out.values() for a in v.values()]
    assert sum(e.get("people", e.get("rows")) for e in items) == len(rows)
