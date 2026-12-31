"""Save the page's data as a dated record. Usage: python3 snapshot.py [page.html]"""
import datetime, json, os, re, sys


def read(path):
    s = open(path, encoding="utf-8").read()

    def block(name, end):
        start = "const %s=" % name
        if start not in s:
            return None
        i = s.index(start) + len(start)
        return json.loads(s[i:s.index(end, i) + len(end) - 1])

    rows = s[s.index("const data=[") + len("const data=["):s.index("\n];")].strip().split("\n")
    shown = re.search(r"[Aa]s of <strong>([^<]+)</strong>", s).group(1)
    return {
        "date": datetime.datetime.strptime(shown, "%d %B %Y").date().isoformat(),
        "data": [json.loads(line.rstrip(",")) for line in rows],
        "figures": block("FIGURES", "\n};"),
        "check": block("CHECK", "];"),
        "sources": block("SOURCES", "};") or {},
        "when": block("WHEN", "};") or {},
        "others": block("OTHERS", "\n];") or [],
    }


if __name__ == "__main__":
    record = read(sys.argv[1] if len(sys.argv) > 1 else "index.html")
    os.makedirs("history", exist_ok=True)
    with open("history/%s.json" % record["date"], "w", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False, separators=(",", ":"))
    days = sorted(n[:-5] for n in os.listdir("history") if re.fullmatch(r"\d{4}-\d\d-\d\d\.json", n))
    with open("history/dates.json", "w") as f:
        json.dump(days, f)
    print("saved", record["date"], "days:", len(days))
