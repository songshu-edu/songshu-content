# -*- coding: utf-8 -*-
"""
镜像差异补抓：按 缺口清单.csv 里「源站有(需补)」的项，三镜像+双UA 逐级取回（含其正文与引用资源）
用法: python y16_mirror_repair.py 新概念二new 8537768624358100235
"""
import os, sys, json, csv, re, time, base64, urllib.parse, threading
import requests
from requests.adapters import HTTPAdapter
from Crypto.Cipher import AES
import urllib3
urllib3.disable_warnings()
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

VOL, BID = sys.argv[1], sys.argv[2]
ROOT = r"D:\YxgsCapture\新概念"
_c = [f"{VOL}-{BID}", f"{VOL.replace('new','')}-{BID}"]
OUT = next((os.path.join(ROOT, x) for x in _c if os.path.isdir(os.path.join(ROOT, x))), os.path.join(ROOT, _c[0]))
VD = os.path.join(ROOT, "_复核")
TREE = rf"D:\YxgsCapture\_xgn\tree_{VOL}.json"
MIR = [("l1rss", "https://l1rss.czbanbantong.com"), ("vfs", "https://vfs.czbanbantong.com"),
       ("ncp", "https://ncp.czbanbantong.com")]
UAS = ["Mozilla/5.0",
       ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36")]
DANCI = "/h5_res_1/xxyy_dancijichuku_1/res/"
TK = "/h5_res_1/xxyy_tkw_1"
S = "4e8759c58fdb413dcc2c243eebab91f6"
LOG = open(os.path.join(VD, f"mirrepair_{VOL}.log"), "a", encoding="utf-8")
lock = threading.Lock()


def log(*a):
    m = " ".join(str(x) for x in a)
    with lock:
        LOG.write(m + "\n"); LOG.flush(); print(m, flush=True)


s = requests.Session()
s.mount("https://", HTTPAdapter(pool_connections=4, pool_maxsize=8))


def q(p):
    return urllib.parse.quote(p if p.startswith("/") else "/" + p, safe="/%:")


def get_any(path):
    """三镜像 x 双UA，返回 (bytes|None, 说明)"""
    for mk, mh in MIR:
        for ua in UAS:
            try:
                r = s.get(mh + q(path), headers={"User-Agent": ua}, timeout=(8, 60), verify=False)
                if r.status_code == 200:
                    return r.content, f"{mk}/{'A' if ua == UAS[0] else 'B'}"
            except Exception:
                pass
    return None, "ALL_FAIL"


def decrypt(raw):
    if not raw:
        return None
    t = raw.decode("utf-8", "ignore").strip()
    if t[:1] in "{[":
        return t
    try:
        ct = base64.b64decode(raw.strip())
    except Exception:
        return None
    for off in range(20):
        try:
            pt = AES.new((S[off:] + S[:off]).encode(), AES.MODE_ECB).decrypt(ct)
            if 1 <= pt[-1] <= 16 and pt[-pt[-1]:] == bytes([pt[-1]]) * pt[-1]:
                pt = pt[:-pt[-1]]
            t2 = pt.decode("utf-8")
            if t2.lstrip()[:1] in "{[":
                return t2
        except Exception:
            pass
    return None


def save(fp, data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    tmp = fp + ".part"
    open(tmp, "wb").write(data); os.replace(tmp, fp)


def safe(x, n=26):
    return re.sub(r'[\\/:*?"<>|\r\n\t]', "_", str(x or "")).strip()[:n]


def ext_of(p):
    return os.path.splitext(str(p).split("?")[0])[1].lower()


AUDIO_KIND = {"wordMp3": "词音", "explainMp3": "释义", "ljMp3": "例句", "dpMp3": "搭配",
              "jcljMp3": "教材例句", "jcdpMp3": "搭配", "single_audio": "课文逐句", "translation_audio": "课文译音"}
IMG_KIND = {"picJpg": "词图", "imgOptions": "干扰图", "role_img": "角色图", "wordVideoCover": "封面"}
DOC_EXT = (".mp3", ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg")

tree = json.load(open(TREE, encoding="utf-8"))


def kids(n):
    return n.get("childList") or []


lessons = []
i = 0
for g in kids(tree["data"]):
    for l in kids(g):
        i += 1
        lessons.append({"seq": i, "tag": f"{i:03d}", "lid": str(l.get("id")), "name": (l.get("name") or "").strip()})
BY_TAG = {L["tag"]: L for L in lessons}

gp = os.path.join(OUT, "缺口清单.csv")
rows = list(csv.DictReader(open(gp, encoding="utf-8-sig")))
todo = [r for r in rows if r["结论"] == "源站有(需补)"]
log(f"[{VOL}] 待补 {len(todo)} 项")
newrows = []
body_jobs = []

for r in todo:
    L = BY_TAG.get(r["课序号"])
    if not L:
        continue
    path = r["源站路径"]
    b, how = get_any(path)
    if not b:
        r["结论"] = "复测仍不可得"; r["说明"] = (r["说明"] + "; 三镜像双UA全失败").strip("; ")
        log(f"   {r['类别']} {r['课序号']} 仍失败")
        continue
    log(f"   {r['类别']} {r['课序号']} 取自 {how} ({len(b)} B)")
    txt = decrypt(b)
    if r["类别"] == "课文目录入口" and txt:
        fn = f"{L['tag']}_{safe(L['name'])}_xxyy_tkw_1.json"
        save(os.path.join(OUT, "课文", fn), txt)
        save(os.path.join(OUT, "其它应用", "xxyy_tkw_1", f"{L['tag']}_{safe(L['name'])}.json"), txt)
        newrows.append([f"课文\\{fn}", path, "课文目录"])
        try:
            d = json.loads(txt)
        except Exception:
            d = {}
        for it in (d.get("id") or []):
            cid = str(it.get("id") or ""); gid = str(it.get("_id_group") or "")
            if cid and gid:
                body_jobs.append({"tag": L["tag"], "gid": gid, "cid": cid,
                                  "title": it.get("lesson_title") or it.get("display_name") or ""})
        r["结论"] = "已补（镜像 %s）" % how
    elif r["类别"] == "词库入口" and txt:
        fn = f"{L['tag']}_{safe(L['name'])}.json"
        save(os.path.join(OUT, "词库", fn), txt)
        save(os.path.join(OUT, "词库", "_原始密文", f"{L['tag']}_{safe(L['name'])}.enc.json"), b)
        newrows.append([f"词库\\{fn}", path, "词库"])
        r["结论"] = "已补（镜像 %s）" % how
    elif r["类别"] in ("提分练", "抄默单"):
        sub = "练习" if r["类别"] == "提分练" else os.path.join("练习", "抄默单")
        nm = f"{L['tag']}_{safe(L['name'])}_提分练.json" if r["类别"] == "提分练" else f"{L['tag']}_{safe(L['name'])}.pdf"
        save(os.path.join(OUT, sub, nm), b)
        newrows.append([os.path.join(sub, nm), path, r["类别"]])
        r["结论"] = "已补（镜像 %s）" % how
    elif r["类别"] == "课文正文" and txt:
        gid = re.search(r"/res/([^/]+)/", path).group(1)
        cid = r["课文/资源id"]
        fnp = os.path.join(OUT, "课文", "正文", gid, cid + ".json")
        save(fnp, txt)
        newrows.append([fp := fnp.replace(OUT + "\\", ""), path, "课文正文"])
        r["结论"] = "已补（镜像 %s）" % how

log(f"[{VOL}] 待补正文 {len(body_jobs)} 篇")
refs = []
for jb in body_jobs:
    lp = os.path.join(OUT, "课文", "正文", jb["gid"], jb["cid"] + ".json")
    txt = None
    if os.path.exists(lp) and os.path.getsize(lp):
        txt = open(lp, encoding="utf-8").read()
    else:
        b, how = get_any(f"{TK}/res/{jb['gid']}/{jb['cid']}/data.json")
        if not b:
            log(f"   正文仍失败 {jb['gid']}/{jb['cid']}")
            continue
        txt = decrypt(b)
        if not txt:
            continue
        save(lp, txt)
        newrows.append([lp.replace(OUT + "\\", ""), f"{TK}/res/{jb['gid']}/{jb['cid']}/data.json", "课文正文"])
        log(f"   正文补入 {jb['gid']}/{jb['cid']} via {how}")
    try:
        d = json.loads(txt)
    except Exception:
        continue
    L = BY_TAG[jb["tag"]]
    base = f"{TK}/res/{jb['gid']}/{jb['cid']}/"
    tagdir = f"/h5_res_1/xxyy_dck_1/tag/{L['lid']}/"

    def walk(o, cur):
        if isinstance(o, dict):
            rp = o.get("rootPath") or o.get("basePath")
            if rp and rp.startswith("/"):
                cur = rp
            for k, v in o.items():
                if isinstance(v, str) and ext_of(v) in DOC_EXT:
                    rel = v.strip()
                    if rel.startswith("/"):
                        refs.append((k, rel, jb["tag"]))
                    else:
                        for bs in (cur, DANCI, tagdir):
                            refs.append((k, bs.rstrip("/") + "/" + rel, jb["tag"]))
                else:
                    walk(v, cur)
        elif isinstance(o, list):
            for v in o:
                walk(v, cur)

    walk(d, base)

seen = set(); ok = 0
for k, path, tag in refs:
    if path in seen:
        continue
    seen.add(path)
    e = ext_of(path)
    if e not in DOC_EXT:
        continue
    kind = AUDIO_KIND.get(k) or IMG_KIND.get(k) or "其它"
    lp = os.path.join(OUT, "音频" if e == ".mp3" else "图片", kind, f"{tag}_{os.path.basename(path)}")
    if os.path.exists(lp) and os.path.getsize(lp) > 200:
        continue
    b, how = get_any(path)
    if b:
        save(lp, b); ok += 1
        newrows.append([lp.replace(OUT + "\\", ""), path, kind])
log(f"[{VOL}] 正文引用补抓 ok={ok}/{len(seen)}")

if newrows:
    old = list(csv.reader(open(os.path.join(OUT, "清单.csv"), encoding="utf-8-sig")))
    have = {tuple(x) for x in old[1:]}
    with open(os.path.join(OUT, "清单.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(old[0])
        for x in old[1:]:
            w.writerow(x)
        for x in newrows:
            if tuple(x) not in have:
                w.writerow(x)

with open(gp, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
log(f"[{VOL}] 完成，仍需补 {sum(1 for r in rows if r['结论']=='源站有(需补)')} 项，清单追加 {len(newrows)}")
