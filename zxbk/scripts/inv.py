import os, json, hashlib, sys
ROOT = r"D:\YxgsCapture\_zxbk"
rows = []
for top in ["raw", "zsy", "api", "trees", "lists"]:
    base = os.path.join(ROOT, top)
    if not os.path.isdir(base): continue
    for dp, dn, fs in os.walk(base):
        for f in fs:
            fp = os.path.join(dp, f)
            rows.append((os.path.relpath(fp, ROOT).replace("\\", "/"), os.path.getsize(fp)))
import collections
agg = collections.Counter(); cnt = collections.Counter()
for rel, n in rows:
    top = rel.split("/")[0] + "/" + (rel.split("/")[1] if rel.count("/") > 0 else "")
    agg[top] += n; cnt[top] += 1
print("total files", len(rows), "bytes", sum(n for _, n in rows), "(%.1f MB)" % (sum(n for _, n in rows) / 1048576))
for k in sorted(agg):
    print("%-34s %5d files %9.1f MB" % (k, cnt[k], agg[k] / 1048576))
json.dump(sorted(rows), open(os.path.join(ROOT, "inventory.json"), "w"), indent=0)
