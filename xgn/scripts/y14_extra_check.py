# -*- coding: utf-8 -*-
"""
补充复测：①新概念二旧 第1课「1.5 文化点滴」是否真无视频 ②H5 两册视频清单 URL 抽样 206
"""
import os, sys, json, csv, time, random, urllib.parse, threading
import requests
from requests.adapters import HTTPAdapter
import urllib3
urllib3.disable_warnings()
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = r"D:\YxgsCapture\新概念"
VD = os.path.join(ROOT, "_复核")
API = "https://api.youxuegaoshou.com/gw/rescenterapi/nrms/rms/v1"
jw = json.load(open(r"D:\YxgsCapture\_jwts.json", encoding="utf-8"))
TOKEN = [k for k, v in jw.items() if any("yxgs.teacher" in str(x) for x in v)][0]
H = {"User-Agent": "Mozilla/5.0", "Authorization": "Bearer " + TOKEN, "tenantId": "1", "clienttype": "teacher"}
s = requests.Session(); s.mount("https://", HTTPAdapter(pool_connections=4, pool_maxsize=8))

out = {}

# ① 1.5 文化点滴：同一模块 id 连试 5 次，并把同课其它 4 个模块作为对照
MID = "5583522030329200735"
tries = []
for i in range(5):
    try:
        r = s.get(API + "/catalogue/promoteInfo_by_id", params={"id": MID}, headers=H, timeout=25, verify=False)
        j = r.json()
        pv = ((j.get("data") or {}).get("promoteVideo") or {})
        tries.append({"code": j.get("code"), "rcode": pv.get("rcode") or "", "keys": list(pv.keys())})
    except Exception as e:
        tries.append({"err": type(e).__name__})
    time.sleep(0.6)
out["1.5文化点滴_5次"] = tries

# 同课对照（第1课 5 个模块）
tree = json.load(open(r"D:\YxgsCapture\_xgn\tree_新概念二old.json", encoding="utf-8"))


def kids(n):
    return n.get("childList") or []


lv1 = kids(tree["data"])
l1 = lv1[0]
ctl = []
for c in kids(l1):
    j = s.get(API + "/catalogue/promoteInfo_by_id", params={"id": str(c.get("id"))}, headers=H, timeout=25, verify=False).json()
    pv = ((j.get("data") or {}).get("promoteVideo") or {})
    ctl.append({"模块": (c.get("name") or "").strip(), "id": str(c.get("id")), "rcode": pv.get("rcode") or "",
                "code": j.get("code")})
out["第1课模块对照"] = ctl

# ② H5 两册视频 URL 抽样
rows = list(csv.DictReader(open(os.path.join(ROOT, "00-视频清单汇总.csv"), encoding="utf-8-sig")))
h5 = [r for r in rows if r["册"] in ("新概念一", "新概念二new")]
random.seed(7)
samp = random.sample(h5, min(30, len(h5)))
res = []
for r in samp:
    u = r["下载地址"]
    try:
        rr = s.get(u, headers={"User-Agent": "Mozilla/5.0", "Range": "bytes=0-0"}, timeout=(6, 25), verify=False, stream=True)
        c = rr.status_code
        rr.close()
    except Exception as e:
        c = "ERR:" + type(e).__name__
    res.append({"册": r["册"], "文件名": r["文件名"], "字节数": r["字节数"], "状态": c})
out["H5视频抽样"] = res

json.dump(out, open(os.path.join(VD, "verify_extra.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: (v if not isinstance(v, list) else v[:6]) for k, v in out.items()}, ensure_ascii=False, indent=1)[:3000])
