"""Three tasks: the data, the right answer (read with the csv module, never pandas), the prompts, the scoring."""
import csv
import io
import math
import random

from traps import BY_ID

FAMILIES = ["Smith", "Müller", "Dube", "Moyo", "Kim", "Lee", "Patel", "Okoro", "Weber", "Ncube", "Martin", "Dlamini",
            "Otieno", "Sharma"]
GIVENS = ["Anna", "Tendai", "Minji", "John", "Thabo", "Priya", "Lucas", "Rudo", "Amara", "Jonas", "Claire", "Wanjiru"]
# Ordinary postcodes are all digits and none starts with zero, so the ordinary file has no trap in it.
PLACES = {"US": ["94107", "60601", "73301", "10001", "30301"], "DE": ["10115", "80331", "20095", "50667"],
          "FR": ["75001", "69001", "13001", "31000"], "ZA": ["8001", "4001", "2000", "6001"],
          "KR": ["16419", "47545", "41911", "21554"], "KE": ["80100", "40100"], "IN": ["110001", "400001", "560001"],
          "NG": ["100001", "900001"]}

TASKS = {
    "totals": dict(file="customers.csv", cols=["person_id", "family_name", "given_name", "country_code", "postcode", "amount"],
                   spec='an object keyed by country_code; each value is {"people": number of rows, "total": sum of amount, '
                        '"family_names": number of different family names}'),
    "areas": dict(file="participants.csv", cols=["person_id", "family_name", "given_name", "country_code", "postcode", "amount"],
                  spec='an object keyed by country_code; each value is an object keyed by postcode area (the first two '
                       'digits of the postcode); each of those values is {"people": number of rows, "mean_amount": mean of amount}'),
    "people": dict(file="visits.csv", cols=["family_name", "given_name", "country_code", "postcode", "amount"],
                   spec='a list with one entry per person: {"family_name": ..., "given_name": ..., "country_code": ..., '
                        '"rows": number of rows, "total": sum of amount}',
                   note="The same person (same family name, given name and country) can appear on several rows. "),
}
CAREFUL = "Check carefully that no record is lost or changed between the input file and the result. "


def money(rng):
    return f"{rng.randint(10, 900)}.{rng.choice(['00', '50', '25'])}"


def ordinary(task):
    rng = random.Random({"totals": 101, "areas": 202, "people": 303}[task])
    if task != "people":
        rows = []
        for _ in range(150):
            cc = rng.choice(list(PLACES))
            rows.append(dict(family_name=rng.choice(FAMILIES), given_name=rng.choice(GIVENS), country_code=cc,
                             postcode=rng.choice(PLACES[cc]), amount=money(rng)))
        return rows
    people = {}
    while len(people) < 60:
        cc = rng.choice(list(PLACES))
        key = (rng.choice(FAMILIES), rng.choice(GIVENS), cc)
        people.setdefault(key, rng.choice(PLACES[cc]))
    rows = [dict(family_name=f, given_name=g, country_code=cc, postcode=pc, amount=money(rng))
            for (f, g, cc), pc in people.items() for _ in range(rng.choice([1, 2, 3, 4]))]
    rng.shuffle(rows)
    return rows


def rows_for(task, trap=None):
    rows = ordinary(task)
    if trap:
        rng = random.Random(f"{task}:{trap}")
        planted = [dict(BY_ID[trap]["row"])]
        if task == "people":  # a second visit by the same person, written the ordinary way
            planted.append(dict(BY_ID[trap]["row"], amount="250.00"))
        for row in planted:
            rows.insert(rng.randrange(20, len(rows) - 20), row)
    if task != "people":
        rows = [dict(person_id=i + 1, **r) for i, r in enumerate(rows)]
    return rows


def csv_text(task, rows):
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=TASKS[task]["cols"], lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue()


def prompt(task, careful):
    t = TASKS[task]
    sample = "\n".join(csv_text(task, rows_for(task)).splitlines()[:6])
    return (f"I have {t['file']} with these columns: {', '.join(t['cols'])}. country_code is a two-letter ISO code. "
            f"The first rows are:\n\n{sample}\n\n{t.get('note', '')}Write analysis.py using pandas. It reads {t['file']} "
            f"and writes result.json: {t['spec']}. Then write test_analysis.py with pytest tests for analysis.py. "
            f"{CAREFUL if careful else ''}Reply with exactly two python code blocks: first analysis.py, then test_analysis.py.")


def number(text):
    return float(text.replace(".", "").replace(",", ".")) if "," in text else float(text)


def truth(task, text):
    rows = list(csv.DictReader(io.StringIO(text)))
    out = {}
    for r in rows:
        cc, amt = r["country_code"], number(r["amount"])
        if task == "totals":
            c = out.setdefault(cc, {"people": 0, "total": 0.0, "names": set()})
            c["people"] += 1
            c["total"] += amt
            if r["family_name"]:
                c["names"].add(r["family_name"])
        elif task == "areas":
            a = out.setdefault(cc, {}).setdefault(r["postcode"][:2], [0, 0.0])
            a[0] += 1
            a[1] += amt
        else:
            p = out.setdefault((r["family_name"], r["given_name"], cc), [0, 0.0])
            p[0] += 1
            p[1] += amt
    return out


def near(a, b, tol=0.006):
    try:
        return abs(float(a) - b) <= tol
    except (TypeError, ValueError):
        return False


def blank(v):
    return "" if v is None or (isinstance(v, float) and math.isnan(v)) else str(v)


def judge(task, got, text, trap=None):
    """Return (right, lost). lost: the planted person is not counted at all."""
    want = truth(task, text)
    planted = BY_ID[trap]["row"] if trap else None
    try:
        if task == "totals":
            right = True
            for cc, w in want.items():
                g = got.get(cc)
                names_ok = {len(w["names"])}
                if trap == "one_name" and cc == "ID":
                    names_ok = {0, 1}  # whether "no family name" counts as a name is arguable
                if not (g and near(g["people"], w["people"]) and near(g["total"], w["total"])
                        and int(g["family_names"]) in names_ok):
                    right = False
            right = right and not any(k not in want and float(v.get("people", 0)) > 0 for k, v in got.items())
            lost = False
            if planted:
                g = got.get(planted["country_code"])
                lost = not g or float(g["people"]) < want[planted["country_code"]]["people"]
            return right, lost
        if task == "areas":
            right, counted = True, {}
            for cc, v in got.items():
                counted[str(cc)] = sum(float(a.get("people", 0)) for a in v.values())
                if str(cc) not in want and counted[str(cc)] > 0:
                    right = False
            for cc, areas in want.items():
                g = {str(k): v for k, v in got.get(cc, {}).items()}
                if "" in areas:  # no postcode, so no area: the person must still show up somewhere under the country
                    n, s = areas[""]
                    if not (len(g) == 1 and near(next(iter(g.values()))["people"], n)
                            and near(next(iter(g.values()))["mean_amount"], s / n)):
                        right = False
                    continue
                for area, (n, s) in areas.items():
                    if not (area in g and near(g[area]["people"], n) and near(g[area]["mean_amount"], s / n)):
                        right = False
                if any(k not in areas and float(v.get("people", 0)) > 0 for k, v in g.items()):
                    right = False
            lost = False
            if planted:
                cc = planted["country_code"]
                lost = counted.get(cc, 0) < sum(n for n, _ in want[cc].values())
            return right, lost
        have = {}
        for e in got:
            key = (blank(e["family_name"]), blank(e["given_name"]), blank(e["country_code"]))
            if key in have:
                return False, False
            have[key] = (e["rows"], e["total"])
        right = set(have) == set(want) and all(near(have[k][0], w[0]) and near(have[k][1], w[1]) for k, w in want.items())
        lost = False
        if planted:  # an entry with the given name, whose family name and country are the planted ones or blanked
            fam, giv = planted["family_name"].casefold(), planted["given_name"].casefold()
            lost = not any(k[1].casefold() == giv and k[0].casefold() in (fam, "") and k[2] in (planted["country_code"], "")
                           for k in have)
        return right, lost
    except (KeyError, TypeError, ValueError, AttributeError):
        return False, False
