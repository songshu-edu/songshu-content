# -*- coding: utf-8 -*-
"""打包四套为 zip（STORED，快），并算 sha256 / 文件数 / 字节数，产出 MANIFEST.json"""
import os, sys, json, zipfile, hashlib, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = r"D:\YxgsCapture\新概念"
PACK = r"D:\YxgsCapture\_pack"
os.makedirs(PACK, exist_ok=True)

SETS = [
    ("新概念一", "新概念一-8537768624358096996"),
    ("新概念二", "新概念二-8537768624358100235"),
    ("新概念二旧版", "新概念二旧版-5583522030329200728"),
    ("新概念三旧版", "新概念三旧版-5948345932660022377"),
]
man = {"created": time.strftime("%Y-%m-%d %H:%M:%S"), "source_root": ROOT, "volumes": []}
for name, dn in SETS:
    src = os.path.join(ROOT, dn)
    zp = os.path.join(PACK, f"{name}.zip")
    n = 0; tot = 0
    t0 = time.time()
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_STORED, allowZip64=True) as z:
        for dp, dns, fns in os.walk(src):
            for f in fns:
                fp = os.path.join(dp, f)
                rel = os.path.relpath(fp, ROOT).replace("\\", "/")
                z.write(fp, rel)
                n += 1; tot += os.path.getsize(fp)
    h = hashlib.sha256()
    with open(zp, "rb") as fh:
        for chunk in iter(lambda: fh.read(8 << 20), b""):
            h.update(chunk)
    zsz = os.path.getsize(zp)
    man["volumes"].append({"套名": name, "目录": dn, "zip": f"{name}.zip", "文件数": n,
                           "原始字节": tot, "zip字节": zsz, "sha256": h.hexdigest()})
    print(f"{name}: {n} 文件 {tot/1048576:.1f} MB -> zip {zsz/1048576:.1f} MB  {time.time()-t0:.0f}s", flush=True)

json.dump(man, open(os.path.join(PACK, "MANIFEST.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(man, ensure_ascii=False, indent=1)[:1200])
