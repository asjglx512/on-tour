"""Run before every publish. Exits non-zero if index.html looks broken."""
import json, re, shutil, subprocess
s = open("index.html", encoding="utf-8").read()
block = s[s.index("const data=[") + len("const data=["):s.index("\n];")]
rows = [json.loads(l.rstrip(",")) for l in block.strip().split("\n")]
assert len(rows) >= 195, "rows missing"
for r in rows:
    assert 5 <= len(r) <= 7, r
    assert r[4] in ("home", "away", "transit", "unk"), r
    place = r[5] if len(r) > 5 else ""
    assert bool(place) == (r[4] in ("away", "transit")), r
    for country in r[5:]:
        assert len(country) <= 40 and not re.search(r"[\d,:/]", country), r
figures = s[s.index("const FIGURES=") + len("const FIGURES="):s.index("\n};") + 2]
json.loads(figures)
assert "PLANES" not in s, "aircraft data must not return"
block = s[s.index("const SOURCES=") + len("const SOURCES="):]
sources = json.loads(block[:block.index(";\n")])
live = {r[1] + "|" + r[3] for r in rows if r[4] != "unk"}
assert set(sources) <= live, "source listed for someone not reported"
for name in sources.values():
    assert len(name) <= 60 and not re.search(r"https?:|www\.|/|<", name), name
block = s[s.index("const WHEN=") + len("const WHEN="):]
when = json.loads(block[:block.index(";\n")])
trips = {r[1] + "|" + r[3] for r in rows if len(r) > 6}
assert set(when) <= trips, "month listed without an announced trip"
for month in when.values():
    assert re.fullmatch(r"(January|February|March|April|May|June|July|August|September|October|November|December) 20\d\d", month), month
import snapshot
record = snapshot.read("index.html")
saved = json.load(open("history/%s.json" % record["date"], encoding="utf-8"))
assert saved == record, "run python3 snapshot.py before check.py"
assert record["date"] in json.load(open("history/dates.json"))
script = s[s.index("<script>") + 8:s.index("</script>")]
if shutil.which("node"):
    subprocess.run(["node", "--check", "-"], input=script, text=True, check=True)
print("ok", len(rows))
