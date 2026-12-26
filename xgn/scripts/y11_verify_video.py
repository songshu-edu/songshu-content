# -*- coding: utf-8 -*-
"""
第1步 复核（视频两册）：把 96x5 / 60 课全部模块重新取 rcode -> play_list -> URL Range 探测(206)
用法: python y11_verify_video.py
产出: D:\YxgsCapture\新概念\_复核\verify_video.json / verify_video.csv
"""
import os, sys, json, csv, time, threading, urllib.parse
import requests
from requests.adapters import HTTPAdapter
import urllib3
urllib3.disable_warnings()
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = r"D:\YxgsCapture\新概念"
VD = os.path.join(ROOT, "_复核"); os.makedirs(VD, exist_ok=True)
API = "https://api.youxuegaoshou.com/gw/rescenterapi/nrms/rms/v1"
CDN = "https://l1rss.czbanbantong.com"
UA_A = "Mozilla/5.0"

# token
jw = json.load(open(r"D:\YxgsCapture\_jwts.json", encoding="utf-8"))
TOKEN = None
for k, v in jw.items():
    if any("yxgs.teacher" in str(x) for x in v):
        TOKEN = k
assert TOKEN
H = {"User-Agent": UA_A, "Authorization": "Bearer " + TOKEN, "tenantId": "1", "clienttype": "teacher"}

lock = threading.Lock()
LOG = open(os.path.join(VD, "verify_video.log"), "a", encoding="utf-8")


def log(*a):
    m = " ".join(str(x) for x in a)
    with lock:
        LOG.write(m + "\n"); LOG.flush(); print(m, flush=True)


_tl = threading.local()


def sess():
    s = getattr(_tl, "s", None)
    if s is None:
        s = requests.Session()
        s.mount("https://", HTTPAdapter(pool_connections=8, pool_maxsize=24))
        _tl.s = s
    return s


def api(path, params):
    for i in range(3):
        try:
            r = sess().get(API + path, params=params, headers=H, timeout=(6, 30), verify=False)
            j = r.json()
            if str(j.get("code")) == "200":
                return j
            time.sleep(0.5 * (i + 1))
            last = j
        except Exception as e:
            time.sleep(0.5 * (i + 1)); last = {"err": type(e).__name__}
    return last if isinstance(last, dict) else {}


def rng(url):
    h = {"User-Agent": UA_A, "Range": "bytes=0-0"}
    for i in range(2):
        try:
            r = sess().get(url, headers=h, timeout=(6, 25), verify=False, stream=True)
            c = r.status_code
            try: r.raw.read(1, decode_content=False)
            except Exception: pass
            r.close()
            if c in (200, 206):
                return c
            if c == 404:
                return 404
            time.sleep(0.4)
            last = c
        except Exception as e:
            last = "ERR:" + type(e).__name__; time.sleep(0.4)
    return last


def kids(n):
    return n.get("childList") or []


BOOKS = [("新概念二old", "新概念二旧版-5583522030329200728"), ("新概念三old", "新概念三旧版-5948345932660022377")]
rows = []
for vol, dn in BOOKS:
    tree = json.load(open(rf"D:\YxgsCapture\_xgn\tree_{vol}.json", encoding="utf-8"))
    root = tree["data"]
    nodes = []

    def walk(n, path):
        ch = kids(n)
        if not ch:
            nodes.append(n)
        for c in ch:
            walk(c, path + [(c.get("name") or "").strip()])

    walk(root, [])
    log(f"[{vol}] 叶子模块 {len(nodes)}")
    jobs = [(vol, n, p) for n, p in [(n, []) for n in nodes]]
    # 取父级名称：单独重走一次记 path
    nodes2 = []

    def walk2(n, path):
        ch = kids(n)
        if not ch:
            nodes2.append((n, path))
        for c in ch:
            walk2(c, path + [(c.get("name") or "").strip()])

    walk2(root, [])

    def do(item):
        n, path = item
        nid = str(n.get("id"))
        pv = api("/catalogue/promoteInfo_by_id", {"id": nid})
        rcode = ((pv.get("data") or {}).get("promoteVideo") or {}).get("rcode") or ""
        out = {"册": vol, "课": " / ".join(path[:-1]) if len(path) > 1 else "", "模块": path[-1] if path else "",
               "模块id": nid, "rcode": rcode}
        if not rcode:
            out.update({"play_list": "NO_RCODE", "条目": 0, "URL可访问": 0, "URL探测": ""})
            return out
        pl = api("/rmsreses/play_list", {"resId": rcode, "ct": 1, "filterType": 0, "teachFlag": 0, "docPreviewType": 0})
        lst = ((pl.get("data") or {}).get("list") or [])
        items = []
        for grp in lst:
            for it in (grp.get("list") or []):
                if it.get("url"):
                    items.append(it)
        codes = []
        for it in items[:4]:
            u = it["url"]
            url = u if u.startswith("http") else CDN + urllib.parse.quote(u if u.startswith("/") else "/" + u, safe="/%:")
            codes.append(rng(url))
        out.update({"play_list": "OK" if items else "EMPTY", "条目": len(items),
                    "URL可访问": sum(1 for c in codes if c in (200, 206)), "URL探测": ",".join(map(str, codes))})
        return out

    from concurrent.futures import ThreadPoolExecutor
    t0 = time.time()
    part = list(ThreadPoolExecutor(6).map(do, nodes2))
    log(f"[{vol}] play_list 校验完成 {len(part)} 模块，耗时 {time.time()-t0:.0f}s")
    rows.extend(part)

bad = [r for r in rows if r["play_list"] != "OK" or r["URL可访问"] == 0]
summ = {}
for r in rows:
    k = (r["册"], r["play_list"])
    summ[str(k)] = summ.get(str(k), 0) + 1
res = {"模块总数": len(rows), "分布": summ, "条目总数": sum(r["条目"] for r in rows),
       "异常模块": [{k: r[k] for k in ("册", "课", "模块", "模块id", "rcode", "play_list", "条目", "URL探测")} for r in bad]}
json.dump(res, open(os.path.join(VD, "verify_video.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with open(os.path.join(VD, "verify_video.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["册", "课", "模块", "模块id", "rcode", "play_list", "条目", "URL可访问", "URL探测"])
    w.writeheader(); w.writerows(rows)
log("[video] 汇总 " + json.dumps(res, ensure_ascii=False)[:2000])
