import json, os, sys
API = r"D:\YxgsCapture\_zxbk\api"
OUT = r"D:\YxgsCapture\_zxbk\trees"
os.makedirs(OUT, exist_ok=True)

def walk(n, depth=0, acc=None):
    kids = n.get("childList") or []
    if not kids:
        acc.append(n.get("name", "").strip())
    else:
        for c in kids:
            walk(c, depth + 1, acc)
    return acc

def normalize(n):
    return {"id": n.get("id"), "name": (n.get("name") or "").strip(),
            "tags": {x.get("tagName"): x.get("enumName") for x in (n.get("itemDTOList") or [])},
            "children": [normalize(c) for c in (n.get("childList") or [])]}

for app in sys.argv[1:]:
    d = os.path.join(API, app)
    ch = json.load(open(os.path.join(d, "children.json"), encoding="utf-8"))
    res = {"app": app, "books": []}
    for c in ch:
        bid, bname = c.get("id"), c.get("name")
        p = os.path.join(d, "cats", f"{bid}.json")
        if not os.path.exists(p):
            res["books"].append({"bookId": bid, "name": bname, "cats": None}); continue
        j = json.load(open(p, encoding="utf-8"))
        data = j.get("data") or {}
        leaves = walk(data, 0, [])
        tags = {x.get("tagName"): x.get("enumName") for x in (data.get("itemDTOList") or [])}
        res["books"].append({"bookId": bid, "name": bname, "leaf_count": len(leaves),
                             "tags": tags, "module_count": len(data.get("childList") or []),
                             "leaves": leaves})
        json.dump(normalize(data), open(os.path.join(OUT, f"{app}_{bid}.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    json.dump(res, open(os.path.join(OUT, f"{app}_tree.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for b in res["books"]:
        print("%-24s %-30s leaf=%s modules=%s tags=%s" % (app, (b.get("name") or "")[:28], b.get("leaf_count"), b.get("module_count"), b.get("tags")))
        if b.get("leaves"):
            print("    first:", b["leaves"][:4])
            print("    last :", b["leaves"][-3:])
