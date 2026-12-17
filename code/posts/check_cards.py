"""Check every card against the BSB: verse cards word for word, every ref must exist. python3 check_cards.py cards2.json"""
import sys, json, os, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "doclf")); import bsb
os.makedirs(bsb.D, exist_ok=True)
for b in "Numbers Galatians Acts Haggai Zephaniah".split(): bsb.BOOKS.setdefault(b, b.lower())
bad = 0
for c in json.load(open(sys.argv[1])):
    if c["type"] == "verse":
        ok, p, full = bsb.check(c["text"], c["ref"]); bad += not ok
        print(c["id"], c["ref"], "OK" if ok else "FAIL", "(full verse)" if bsb.norm(full).strip('"') == bsb.norm(c["text"]) else "(partial)")
    for r in [x[1] for x in c.get("lines", [])] + ([c["ref"]] if "ref" in c else []): bsb.verse_text(r)
    m = re.search(r"\(BSB\): ([^?]+?\.) ", c["caption"])
    if m and c["type"] == "prayer": ok, p, f = bsb.check(m.group(1), c["ref"]); bad += not ok; print(c["id"], "caption", "OK" if ok else "FAIL " + p)
print("BAD", bad)
