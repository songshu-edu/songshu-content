import json, sys
p = sys.argv[1]
d = json.load(open(p, encoding="utf-8"))
def pr(n, dep=0):
    print("  " * dep + "- " + n["name"] + ("  [" + ",".join(v for v in n.get("tags", {}).values() if v) + "]" if n.get("tags") else ""))
    for c in n["children"][:40]:
        pr(c, dep + 1)
pr(d)
