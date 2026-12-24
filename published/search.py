"""Fetch the three fixed searches from Zenodo (no account) and keep the raw lists."""
import json
import time
import urllib.parse
import urllib.request

QUERIES = {
    "A": "title:(country OR countries) AND resource_type.type:software",
    "B": 'description:(postcode OR postcodes OR "postal code" OR "zip code") AND resource_type.type:software',
    "C": 'description:(surname OR surnames OR "author names" OR "family name") AND resource_type.type:software',
}
for key, q in QUERIES.items():
    url = "https://zenodo.org/api/records?" + urllib.parse.urlencode({"q": q, "sort": "mostrecent", "size": 25, "page": 1})
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-check"}), timeout=60) as r:
        d = json.load(r)
    out = []
    for h in d["hits"]["hits"]:
        m = h["metadata"]
        out.append({"id": h["id"], "date": m.get("publication_date"), "licence": (m.get("license") or {}).get("id"),
                    "title": m["title"], "files": [{"key": f["key"], "size": f["size"], "url": f["links"]["self"]} for f in h.get("files", [])]})
    json.dump({"query": q, "total": d["hits"]["total"], "hits": out}, open(f"search-{key}.json", "w"), indent=1, ensure_ascii=False)
    print(key, d["hits"]["total"])
    for i, h in enumerate(out):
        mb = sum(f["size"] for f in h["files"]) / 1e6
        print(f"{key}{i:02d} {h['id']} {h['licence']} {mb:.1f}MB {[f['key'].split('/')[-1][-28:] for f in h['files']][:3]} | {h['title'][:70]}")
    time.sleep(2)
