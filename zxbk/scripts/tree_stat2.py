import json, glob, os
OUT = r"D:\YxgsCapture\_zxbk\trees"
for f in sorted(glob.glob(os.path.join(OUT, "*_tree.json"))):
    d = json.load(open(f, encoding="utf-8"))
    for b in d["books"]:
        lv = b.get("leaves") or []
        if not lv: continue
        print("%-22s %-24s leaves=%-3d modules=%-2d" % (d["app"], (b["name"] or "")[:22], len(lv), b.get("module_count") or 0))
# vip 锁定分布（以树文件里的 tags 计）
for f in sorted(glob.glob(os.path.join(OUT, "*.json"))):
    if f.endswith("_tree.json"): continue
    d = json.load(open(f, encoding="utf-8"))
    vip = 0; tot = 0
    def w(n):
        global vip, tot
        ks = n.get("children") or []
        if not ks:
            tot += 1
            if any(v == "学科vip" for v in (n.get("tags") or {}).values()): vip += 1
        for c in ks: w(c)
    w(d)
    print("%-46s leaves=%-3d vip_locked=%d" % (os.path.basename(f)[:46], tot, vip))
