# -*- coding: utf-8 -*-
"""
新概念一 教材例句(jclj) 逐条核对：哪些 tag 目录路径 404、本地是否已有同词音频、跨镜像抽样复测
产出: D:\YxgsCapture\新概念\_复核\jclj_核对.csv / jclj_抽样复测.csv
"""
import os, sys, json, csv, re, random, urllib.parse
import requests
from requests.adapters import HTTPAdapter
import urllib3
urllib3.disable_warnings()
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = r"D:\YxgsCapture\新概念"
OUT = os.path.join(ROOT, "新概念一-8537768624358096996")
VD = os.path.join(ROOT, "_复核")
TREE = r"D:\YxgsCapture\_xgn\tree_新概念一.json"
MIR = [("l1rss", "https://l1rss.czbanbantong.com"), ("vfs", "https://vfs.czbanbantong.com"),
       ("ncp", "https://ncp.czbanbantong.com")]
UA_A = "Mozilla/5.0"
UA_B = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36")
s = requests.Session()
s.mount("https://", HTTPAdapter(pool_connections=4, pool_maxsize=16))


def q(p):
    return urllib.parse.quote(p if p.startswith("/") else "/" + p, safe="/%:")


def code(url, ua):
    try:
        r = s.get(url, headers={"User-Agent": ua, "Range": "bytes=0-0"}, timeout=(6, 20), verify=False, stream=True)
        c = r.status_code
        try: r.raw.read(1)
        except Exception: pass
        r.close()
        return c
    except Exception as e:
        return "ERR:" + type(e).__name__


tree = json.load(open(TREE, encoding="utf-8"))


def kids(n):
    return n.get("childList") or []


lessons = []
i = 0
for g in kids(tree["data"]):
    for l in kids(g):
        i += 1
        lessons.append({"tag": f"{i:03d}", "lid": str(l.get("id")), "name": (l.get("name") or "").strip()})

# 本地教材例句文件名集合
JDIR = os.path.join(OUT, "音频", "教材例句")
local = set(os.listdir(JDIR)) if os.path.isdir(JDIR) else set()

rows = []
for L in lessons:
    d = os.path.join(OUT, "词库")
    cand = [f for f in os.listdir(d) if f.startswith(L["tag"] + "_") and f.endswith(".json")] if os.path.isdir(d) else []
    if not cand:
        continue
    wj = json.load(open(os.path.join(d, sorted(cand)[0]), encoding="utf-8"))
    for wd in (wj.get("words") or []):
        for it in (wd.get("jcljs") or []):
            rel = (it.get("jcljMp3") or "").strip()
            if not rel:
                continue
            path = f"/h5_res_1/xxyy_dck_1/tag/{L['lid']}/" + rel
            own = f"{L['tag']}_{rel}"
            same = [f for f in local if f.endswith("_" + rel)]
            rows.append({"课序号": L["tag"], "课id": L["lid"], "词": wd.get("word", ""), "源站路径": path,
                         "本课文件": own if own in local else "", "同词其它课副本": same[0] if same else ""})

print(f"jclj 引用 {len(rows)} 条；本课有文件 {sum(1 for r in rows if r['本课文件'])}；"
      f"仅他课有副本 {sum(1 for r in rows if not r['本课文件'] and r['同词其它课副本'])}；"
      f"全无 {sum(1 for r in rows if not r['本课文件'] and not r['同词其它课副本'])}")

# l1rss 状态
for r in rows:
    r["l1rss_UA_A"] = code(MIR[0][1] + q(r["源站路径"]), UA_A)

c404 = [r for r in rows if r["l1rss_UA_A"] == 404]
print(f"l1rss 404 路径 {len(c404)} 条")

# 抽样 40 条 404 做三镜像双UA
random.seed(20261226)
samp = random.sample(c404, min(40, len(c404)))
for r in samp:
    for mk, mh in MIR:
        for uk, ua in (("UA_A", UA_A), ("UA_B", UA_B)):
            c = code(mh + q(r["源站路径"]), ua)
            r[f"{mk}_{uk}"] = c
            if c in (200, 206):
                break
        if str(r.get(f"{mk}_UA_A")) in ("200", "206") or str(r.get(f"{mk}_UA_B")) in ("200", "206"):
            break

with open(os.path.join(VD, "jclj_核对.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["课序号", "课id", "词", "源站路径", "本课文件", "同词其它课副本", "l1rss_UA_A"],
                       extrasaction="ignore")
    w.writeheader(); w.writerows(rows)

with open(os.path.join(VD, "jclj_抽样复测.csv"), "w", encoding="utf-8-sig", newline="") as f:
    cols = ["课序号", "课id", "词", "源站路径", "同词其它课副本"]
    for mk, _ in MIR:
        cols += [f"{mk}_UA_A", f"{mk}_UA_B"]
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
    w.writeheader(); w.writerows(samp)

print("抽样复测完成")
