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
script = s[s.index("<script>") + 8:s.index("</script>")]
if shutil.which("node"):
    subprocess.run(["node", "--check", "-"], input=script, text=True, check=True)
print("ok", len(rows))
