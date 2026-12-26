import json, sys
d = json.load(open(r"D:\YxgsCapture\_zxbk\gap_evidence.json", encoding="utf-8"))
for rec in d:
    print("==", rec["gap_id"], rec["area"], "|", rec["verdict"])
    seen = set()
    for p in rec["probes"]:
        k = (p["url"], p["status"])
        if k in seen: continue
        seen.add(k)
        print("   %s %s [%s] %s" % (p["status"], p["url"][-70:], p["ua"], p["body_head"][:150]))
