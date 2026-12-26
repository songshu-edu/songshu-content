# -*- coding: utf-8 -*-
"""本地清理：删大件素材与分卷，只留小件；记账前后体量"""
import os, json, shutil
ROOT = r"D:\YxgsCapture\_zxbk"
def size(p):
    if os.path.isfile(p): return os.path.getsize(p)
    t = 0
    for dp, _, fs in os.walk(p):
        for f in fs:
            try: t += os.path.getsize(os.path.join(dp, f))
            except OSError: pass
    return t
def files(p):
    if os.path.isfile(p): return 1
    n = 0
    for dp, _, fs in os.walk(p): n += len(fs)
    return n

before = {"bytes": size(ROOT), "files": files(ROOT)}
TARGETS = ["raw", "zsy/audio", "_tar"]
log = []
for t in TARGETS:
    p = os.path.join(ROOT, t)
    if os.path.exists(p):
        b, f = size(p), files(p)
        shutil.rmtree(p)
        log.append({"path": t, "files": f, "bytes": b})
        print("deleted", t, f, "files", b, "bytes")
after = {"bytes": size(ROOT), "files": files(ROOT)}
json.dump({"before": before, "after": after, "deleted": log},
          open(os.path.join(ROOT, "cleanup_ledger.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("before %.1f MB / %d files" % (before["bytes"] / 1048576, before["files"]))
print("after  %.1f MB / %d files" % (after["bytes"] / 1048576, after["files"]))
print("freed  %.1f MB" % ((before["bytes"] - after["bytes"]) / 1048576))
