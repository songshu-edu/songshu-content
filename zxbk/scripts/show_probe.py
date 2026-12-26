import json, sys, os
p = r"D:\YxgsCapture\_zxbk\lists\probe_last.json"
d = json.load(open(p, encoding="utf-8"))
grep = sys.argv[1] if len(sys.argv) > 1 else ""
us = d["urls"] if "urls" in d else []
print("N", d.get("n"), "grep", grep)
for u in us:
    if not grep or grep in u:
        print(u[:170])
