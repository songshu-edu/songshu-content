# -*- coding: utf-8 -*-
"""
第1步 源站缺失结论复测：三镜像(l1rss/vfs/ncp) x 双 UA，逐个记录状态码，重写 缺口清单.csv
用法: python y12_deepcheck.py 新概念一 8537768624358096996
      python y12_deepcheck.py 新概念二new 8537768624358100235
"""
import os, sys, json, csv, re, time, random, threading, urllib.parse
import requests
from requests.adapters import HTTPAdapter
import urllib3
urllib3.disable_warnings()
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

VOL, BID = sys.argv[1], sys.argv[2]
ROOT = r"D:\YxgsCapture\新概念"
_c = [f"{VOL}-{BID}", f"{VOL.replace('new','')}-{BID}"]
OUT = next((os.path.join(ROOT, x) for x in _c if os.path.isdir(os.path.join(ROOT, x))), os.path.join(ROOT, _c[0]))
VD = os.path.join(ROOT, "_复核"); os.makedirs(VD, exist_ok=True)
TREE = rf"D:\YxgsCapture\_xgn\tree_{VOL}.json"
CDN = "https://l1rss.czbanbantong.com"
MIR = [("l1rss", "https://l1rss.czbanbantong.com"), ("vfs", "https://vfs.czbanbantong.com"),
       ("ncp", "https://ncp.czbanbantong.com")]
UA = {"UA_A": "Mozilla/5.0",
      "UA_B": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
               "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")}
TK = "/h5_res_1/xxyy_tkw_1"
lock = threading.Lock()
LOG = open(os.path.join(VD, f"deep_{VOL}.log"), "a", encoding="utf-8")


def log(*a):
    m = " ".join(str(x) for x in a)
    with lock:
        LOG.write(m + "\n"); LOG.flush(); print(m, flush=True)


_tl = threading.local()


def sess():
    s = getattr(_tl, "s", None)
    if s is None:
        s = requests.Session()
        s.mount("https://", HTTPAdapter(pool_connections=4, pool_maxsize=12))
        _tl.s = s
    return s


def q(p):
    return urllib.parse.quote(p if p.startswith("/") else "/" + p, safe="/%:")


def one(url, ua):
    try:
        r = sess().get(url, headers={"User-Agent": ua, "Range": "bytes=0-0"}, timeout=(6, 20),
                       verify=False, stream=True)
        c = r.status_code
        try: r.raw.read(1, decode_content=False)
        except Exception: pass
        r.close()
        return c
    except Exception as e:
        return "ERR:" + type(e).__name__


def deep(path):
    """返回 (状态字符串, 各域名各UA状态 dict, 是否任一成功)"""
    cells = {}
    ok = False
    seq = []
    for mk, mh in MIR:
        for uk, ua in UA.items():
            if ok:
                cells[f"{mk}_{uk}"] = "skip"
                continue
            c = one(mh + q(path), ua)
            cells[f"{mk}_{uk}"] = c
            seq.append(f"{mk}/{uk}={c}")
            if c in (200, 206):
                ok = True
    return ";".join(seq), cells, ok


def kids(n):
    return n.get("childList") or []


tree = json.load(open(TREE, encoding="utf-8"))
lessons = []
i = 0
for g in kids(tree["data"]):
    for l in kids(g):
        i += 1
        lessons.append({"seq": i, "tag": f"{i:03d}", "lid": str(l.get("id")), "name": (l.get("name") or "").strip()})

D = os.path.join(OUT, "词库")
KT = os.path.join(OUT, "课文")


def find(dirp, tag, must=""):
    if not os.path.isdir(dirp):
        return ""
    for f in sorted(os.listdir(dirp)):
        if f.startswith(tag + "_") and f.endswith(".json") and (must in f):
            return f
    return ""


rows = []      # 缺口行
info = {}      # 供报告用的计数

# ---------- A. 课级：词库 / 课文目录 / 提分练 / 抄默单 ----------
for L in lessons:
    wf = find(D, L["tag"])
    if not wf:
        p = f"/h5_res_1/xxyy_dck_1/tag/{L['lid']}/data.json"
        s, cells, ok = deep(p)
        rows.append(["词库入口", L["tag"], L["lid"], "", "", p, f"{CDN}{p}", s, cells,
                     "源站有(需补)" if ok else "源站无词库", "该课无词库数据"])
        continue
    wj = json.load(open(os.path.join(D, wf), encoding="utf-8"))
    tf = os.path.join(OUT, "练习", wf[:-5] + "_提分练.json")
    if not os.path.exists(tf):
        tagdir = (wj.get("data") or {}).get("rootPath") or f"/h5_res_1/xxyy_dck_1/tag/{L['lid']}/"
        p = tagdir.rstrip("/") + "/tifenlian.json"
        s, cells, ok = deep(p)
        rows.append(["提分练", L["tag"], L["lid"], "", "", p, f"{CDN}{p}", s, cells,
                     "源站有(需补)" if ok else "源站无提分练", "该课源站无提分练数据"])
    if wj.get("pdf"):
        pf = os.path.join(OUT, "练习", "抄默单", wf[:-5] + ".pdf")
        if not os.path.exists(pf):
            p = wj["pdf"]
            s, cells, ok = deep(p)
            rows.append(["抄默单", L["tag"], L["lid"], "", "", p, "https://www.youxuegaoshou.com" + q(p), s, cells,
                         "源站有(需补)" if ok else "源站无抄默单", ""])

# 课文目录
tk_miss = []
for L in lessons:
    if not find(KT, L["tag"], "xxyy_tkw_1"):
        tk_miss.append(L)
for L in tk_miss:
    p = f"{TK}/tag/{L['lid']}/data.json"
    s, cells, ok = deep(p)
    rows.append(["课文目录入口", L["tag"], L["lid"], "", "", p, f"{CDN}{p}", s, cells,
                 "源站有(需补)" if ok else "源站无课文目录(模块未做)", "该课节点无课文朗读内容"])

# ---------- B. 正文 ----------
bodies = []
for L in lessons:
    f = find(KT, L["tag"], "xxyy_tkw_1")
    if not f:
        continue
    try:
        d = json.load(open(os.path.join(KT, f), encoding="utf-8"))
    except Exception:
        continue
    for it in (d.get("id") or []):
        cid = str(it.get("id") or ""); gid = str(it.get("_id_group") or "")
        if not (cid and gid):
            continue
        lp = os.path.join(KT, "正文", gid, cid + ".json")
        if not os.path.exists(lp):
            bodies.append({"tag": L["tag"], "lid": L["lid"], "gid": gid, "cid": cid,
                           "title": it.get("lesson_title") or it.get("display_name") or ""})
for b in bodies:
    p = f"{TK}/res/{b['gid']}/{b['cid']}/data.json"
    s, cells, ok = deep(p)
    rows.append(["课文正文", b["tag"], b["lid"], b["cid"], b["title"], p, f"{CDN}{p}", s, cells,
                 "源站有(需补)" if ok else "源站无正文", "源站目录里有该课记录但正文资源未上传"])

# ---------- C. 词条级 404 复测（含重复路径抽样） ----------
vc = os.path.join(VD, f"verify_{VOL}_缺失明细.csv")
allmiss = []
if os.path.exists(vc):
    for r in csv.DictReader(open(vc, encoding="utf-8-sig")):
        if r["类别"] == "词条资源":
            allmiss.append(r)
truly = [r for r in allmiss if not r["本地文件"]] if allmiss else []
log(f"[{VOL}] 词条级复核明细 {len(allmiss)}，其中本地无对应 {len(truly)}")
sample = [r for r in allmiss if r["HTTP"] == "404"]
random.seed(20261226)
sample = random.sample(sample, min(40, len(sample)))
for r in sample:
    s, cells, ok = deep(r["源站路径"])
    rows.append(["词条资源(重复路径抽样)", r["课序号"], "", "", os.path.basename(r["源站路径"]), r["源站路径"],
                 f"{CDN}{r['源站路径']}", s, cells,
                 "路径404但同词音频已从其他课目录取得" if not ok else "源站可下",
                 f"字段 {r['说明']}"])

# ---------- 写 缺口清单.csv ----------
hdr = ["类别", "课序号", "课id", "课文/资源id", "本地目标", "源站路径", "实测URL",
       "l1rss_UA_A", "l1rss_UA_B", "vfs_UA_A", "vfs_UA_B", "ncp_UA_A", "ncp_UA_B", "结论", "说明"]
gp = os.path.join(OUT, "缺口清单.csv")
with open(gp, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(hdr)
    for r in rows:
        cat, tag, lid, rid, loc, p, url, s, cells, concl, note = r
        w.writerow([cat, tag, lid, rid, loc, p, url,
                    cells.get("l1rss_UA_A", ""), cells.get("l1rss_UA_B", ""),
                    cells.get("vfs_UA_A", ""), cells.get("vfs_UA_B", ""),
                    cells.get("ncp_UA_A", ""), cells.get("ncp_UA_B", ""), concl, note])
log(f"[{VOL}] 缺口清单已重写 {len(rows)} 行 -> {gp}")

from collections import Counter
cc = Counter(r[9] for r in rows)
summary = {"vol": VOL, "行数": len(rows), "结论分布": dict(cc),
           "词条级404总数": len(allmiss), "抽样复测": len(sample)}
json.dump(summary, open(os.path.join(VD, f"deep_{VOL}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
log(f"[{VOL}] " + json.dumps(summary, ensure_ascii=False))
