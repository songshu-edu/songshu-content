# -*- coding: utf-8 -*-
"""
导出四套新概念的视频资源清单（不下载视频）
- 新概念一/新概念二(new)：type=5，取模块 note 里含 |video 的视频模块
- 新概念二old / 新概念三old：type=3，取全部模块
输出：D:\\YxgsCapture\\新概念\\<册目录>\\视频清单.csv  + 汇总 00-视频清单汇总.csv
"""
import os, sys, json, ssl, csv, time, threading, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
API = "https://api.youxuegaoshou.com/gw/rescenterapi/nrms/rms/v1"
ROOT = r"D:\YxgsCapture\新概念"
TREES = r"D:\YxgsCapture\_xgn"
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
jw = json.load(open(r"D:\YxgsCapture\_jwts.json", encoding="utf-8"))
TOK = [k for k, v in jw.items() if any("yxgs.teacher" in str(x) for x in v)][0]
H = {"User-Agent": "Mozilla/5.0", "Authorization": "Bearer " + TOK, "tenantId": "1", "clienttype": "teacher"}
lock = threading.RLock()
LOG = open(os.path.join(ROOT, "_video_export.log"), "w", encoding="utf-8")


def log(*a):
    with lock:
        LOG.write(" ".join(str(x) for x in a) + "\n")
        LOG.flush()


def api(path, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(API + path, headers=H), timeout=40, context=ctx) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            time.sleep(0.5 * (i + 1))
    return None


def kids(n):
    return n.get("childList") or []


def quality(fn):
    f = fn.lower()
    if "1920x1080" in f:
        return "1080P"
    if "1280x720" in f:
        return "720P"
    if "720x400" in f or "720x404" in f:
        return "720x400"
    if "960x540" in f:
        return "540P"
    if "hd" in f:
        return "HD"
    return ""


BOOKS = [("新概念一", "8537768624358096996", 5), ("新概念二new", "8537768624358100235", 5),
         ("新概念二old", "5583522030329200728", 3), ("新概念三old", "5948345932660022377", 3)]
DIRS = {"新概念一": r"D:\YxgsCapture\新概念\新概念一-8537768624358096996",
        "新概念二new": r"D:\YxgsCapture\新概念\新概念二-8537768624358100235",
        "新概念二old": r"D:\YxgsCapture\新概念\新概念二旧版-5583522030329200728",
        "新概念三old": r"D:\YxgsCapture\新概念\新概念三旧版-5948345932660022377"}
for d in DIRS.values():
    os.makedirs(os.path.join(d, "视频清单"), exist_ok=True)

all_rows = []
tot_mods = 0
for vol, bid, typ in BOOKS:
    tree = json.load(open(os.path.join(TREES, f"tree_{vol}.json"), encoding="utf-8"))["data"]
    mods = []   # (lessonName, moduleName, id)
    if typ == 5:
        for g in kids(tree):
            for les in kids(g):
                for m in kids(les):
                    note = str(m.get("note") or "")
                    nm = (m.get("name") or "").strip()
                    if "|video" in note or "视频" in nm or "动画" in nm or "精讲" in nm:
                        mods.append((les.get("name") or "", nm, str(m.get("id")), note))
    else:
        # type=3：根 → (课堂/册) → 课 → 模块
        def walk(n, path):
            ch = kids(n)
            if not ch:
                mods.append((path[-2] if len(path) > 1 else "", (n.get("name") or "").strip(),
                             str(n.get("id")), str(n.get("note") or "")))
                return
            for c in ch:
                walk(c, path + [(n.get("name") or "").strip()])
        walk(tree, [])
    log(f"[{vol}] 视频模块 {len(mods)} 个")
    tot_mods += len(mods)
    rows = []

    def do(m):
        lesson, mname, mid, note = m
        r = api(f"/catalogue/promoteInfo_by_id?id={mid}")
        if not r or str(r.get("code")) != "200":
            return (lesson, mname, mid, "", "", "", "", "", "promoteInfo失败")
        d = r.get("data") or {}
        pv = d.get("promoteVideo") or {}
        rc = str(pv.get("rcode") or "")
        if not rc:
            return (lesson, mname, mid, "", "", "", "", "", "无视频")
        r2 = api(f"/rmsreses/play_list?resId={rc}&ct=1&filterType=0&teachFlag=0&docPreviewType=0")
        if not r2 or str(r2.get("code")) != "200":
            return (lesson, mname, mid, rc, "", "", "", "", "play_list失败")
        out = []
        for g in (r2.get("data") or {}).get("list") or []:
            for it in g.get("list") or []:
                fn = str(it.get("fileName") or "")
                size = it.get("size") or 0
                u = str(it.get("url") or "")
                out.append((lesson, mname, mid, rc, fn, size, "https://l1rss.czbanbantong.com" + u,
                            quality(fn), ""))
        return out or (lesson, mname, mid, rc, "", "", "", "", "播放列表空")

    with ThreadPoolExecutor(8) as ex:
        for res in ex.map(do, mods):
            if isinstance(res, tuple):
                rows.append(res)
            else:
                rows.extend(res)
    fn = os.path.join(DIRS[vol], "视频清单", f"{vol}-视频清单.csv")
    with open(fn, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["课名", "模块名", "模块id", "rcode", "文件名", "字节数", "下载地址", "清晰度", "备注"])
        for r in rows:
            w.writerow(r)
    okn = sum(1 for r in rows if not r[-1])
    sz = sum(int(r[5]) for r in rows if r[5])
    log(f"[{vol}] 写出 {len(rows)} 行，有效 {okn}，合计 {sz/1073741824:.2f} GB")
    for r in rows:
        all_rows.append((vol,) + r)

with open(os.path.join(ROOT, "00-视频清单汇总.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["册", "课名", "模块名", "模块id", "rcode", "文件名", "字节数", "下载地址", "清晰度", "备注"])
    for r in all_rows:
        w.writerow(r)

by = {}
for r in all_rows:
    volt, size, note = r[0], r[6], r[-1]
    by.setdefault(volt, {"rows": 0, "bytes": 0, "fail": 0})
    by[volt]["rows"] += 1
    if note:
        by[volt]["fail"] += 1
    else:
        by[volt]["bytes"] += int(size or 0)
for k, v in by.items():
    log(f"汇总 {k}: 行 {v['rows']}，异常 {v['fail']}，总量 {v['bytes']/1073741824:.2f} GB")
log(f"总模块 {tot_mods}，总行 {len(all_rows)}")
