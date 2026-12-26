import json, hashlib, os
ROOT = r"D:\YxgsCapture\_zxbk"
MAP = {"zxbk/report_v2.md": "专项板块测绘报告_v2.md", "zxbk/gap_list.csv": "缺口清单.csv",
       "zsy/replica_plan.md": "zsy/复刻方案.md"}
d = json.load(open(os.path.join(ROOT, "upload_verify.json"), encoding="utf-8"))
for item in d["repo"]["sample_readback"]:
    p, s16, n = item[0], item[1], item[2]
    local = MAP.get(p)
    if not local:
        if p.startswith("zxbk/"):
            local = p[len("zxbk/"):]
        elif p.startswith("zsy/"):
            local = p
    fp = os.path.join(ROOT, local)
    if not os.path.exists(fp):
        print(p, s16, n, "LOCAL-MISSING", local); continue
    lh = hashlib.sha256(open(fp, "rb").read()).hexdigest()[:16]
    print(p, "server", s16, "local", lh, "MATCH" if lh == s16 else "DIFF", n, os.path.getsize(fp))
