import json, os, glob
API = r"D:\YxgsCapture\_zxbk\api"
rows = []
for d in sorted(os.listdir(API)):
    p = os.path.join(API, d)
    if not os.path.isdir(p): continue
    msg = os.path.join(p, "cat_subject_message.json")
    code = sub = None
    if os.path.exists(msg):
        j = json.load(open(msg, encoding="utf-8"))
        code = j.get("code"); sub = (j.get("message") or "")[:60]
    ch = []
    cp = os.path.join(p, "children.json")
    if os.path.exists(cp):
        ch = json.load(open(cp, encoding="utf-8"))
    cats = len(glob.glob(os.path.join(p, "cats", "*.json")))
    rows.append((d, str(code), sub, len(ch), cats, (ch[0].get("name") if ch else "")[:24]))
for r in rows:
    print("%-24s code=%-4s children=%-2d cats=%-2d %-26s %s" % (r[0], r[1], r[3], r[4], r[2] or "", r[5]))
print("total apps", len(rows), "code!=200:", [r[0] for r in rows if r[1] != "200"])
