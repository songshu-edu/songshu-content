# -*- coding: utf-8 -*-
"""
第1步 补抓修复：按复核明细把「源站可下但本地缺」的全部补下来（含缺失的课文目录及其正文/资源）
用法: python y15_repair.py 新概念一 8537768624358096996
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
_cands = [f"{VOL}-{BID}", f"{VOL.replace('new','')}-{BID}"]
OUT = next((os.path.join(ROOT, c) for c in _cands if os.path.isdir(os.path.join(ROOT, c))), os.path.join(ROOT, _cands[0]))
VD = os.path.join(ROOT, "_复核")
TREE = rf"D:\YxgsCapture\_xgn\tree_{VOL}.json"
CDN = "https://l1rss.czbanbantong.com"
DANCI = "/h5_res_1/xxyy_dancijichuku_1/res/"
TK = "/h5_res_1/xxyy_tkw_1"
S = "4e8759c58fdb413dcc2c243eebab91f6"
UA = {"User-Agent": "Mozilla/5.0"}
LOG = open(os.path.join(VD, f"repair_{VOL}.log"), "a", encoding="utf-8")
lock = threading.Lock()


def log(*a):
    m = " ".join(str(x) for x in a)
    with lock:
        LOG.write(m + "\n"); LOG.flush(); print(m, flush=True)


s = requests.Session()
s.mount("https://", HTTPAdapter(pool_connections=4, pool_maxsize=8))
s.headers.update(UA)


def q(p):
    if not p.startswith("/"):
        p = "/" + p
    return urllib.parse.quote(p, safe="/%:")


def get(path, tries=4):
    """返回 (bytes|None, 状态码)"""
    url = CDN + q(path)
    last = None
    for i in range(tries):
        try:
            r = s.get(url, timeout=(8, 40), verify=False)
            if r.status_code == 200:
                return r.content, 200
            if r.status_code == 404:
                return None, 404
            last = r.status_code
            time.sleep(0.6 * (i + 1))
        except Exception as e:
            last = "ERR:" + type(e).__name__
            time.sleep(0.6 * (i + 1))
    return None, last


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
    open(tmp, "wb").write(data)
    os.replace(tmp, fp)


def safe(x, n=26):
    return re.sub(r'[\\/:*?"<>|\r\n\t]', "_", str(x or "")).strip()[:n]


def ext_of(p):
    return os.path.splitext(str(p).split("?")[0])[1].lower()


AUDIO_KIND = {"wordMp3": "词音", "explainMp3": "释义", "ljMp3": "例句", "dpMp3": "搭配",
              "jcljMp3": "教材例句", "jcdpMp3": "搭配", "single_audio": "课文逐句",
              "translation_audio": "课文译音"}
IMG_KIND = {"picJpg": "词图", "imgOptions": "干扰图", "role_img": "角色图", "wordVideoCover": "封面"}
DOC_EXT = (".mp3", ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg")

# ---- 课节点信息 ----
tree = json.load(open(TREE, encoding="utf-8"))


def kids(n):
    return n.get("childList") or []


lessons = []
seq = 0
for g in kids(tree["data"]):
    for l in kids(g):
        seq += 1
        lessons.append({"seq": seq, "tag": f"{seq:03d}", "gid": str(g.get("id")), "lid": str(l.get("id")),
                        "name": (l.get("name") or "").strip()})
BY_LID = {L["lid"]: L for L in lessons}

# ---- 读复核明细 ----
csvp = os.path.join(VD, f"verify_{VOL}_缺失明细.csv")
rows = list(csv.DictReader(open(csvp, encoding="utf-8-sig"))) if os.path.exists(csvp) else []
todo_res = [r for r in rows if r["类别"] == "词条资源" and r["HTTP"] in ("200", "206")]
todo_entry = [r for r in rows if r["类别"].endswith("入口") and r["HTTP"] in ("200", "206")]
log(f"[{VOL}] 待补 资源 {len(todo_res)} 条 / 入口 {len(todo_entry)} 条")

new_rows = []      # 追加到 清单.csv
cnt = {"ok": 0, "fail": 0, "bytes": 0}
fails = []

# ---- 1) 资源补抓（顺序 + 退避，避免再被限流误判） ----
for r in todo_res:
    path = r["源站路径"]
    tag = r["课序号"]
    kind_field = r["说明"] or ""
    e = ext_of(path)
    base_d = os.path.join(OUT, "音频" if e == ".mp3" else "图片")
    kind = AUDIO_KIND.get(kind_field) or IMG_KIND.get(kind_field) or "其它"
    lp = os.path.join(base_d, kind, f"{tag}_{os.path.basename(path)}")
    if os.path.exists(lp) and os.path.getsize(lp) > 200:
        continue
    b, st = get(path)
    if b:
        save(lp, b)
        cnt["ok"] += 1; cnt["bytes"] += len(b)
        new_rows.append([lp.replace(OUT + "\\", ""), path, kind])
    else:
        cnt["fail"] += 1
        fails.append([tag, path, st])
        log(f"   失败 {st} {path}")
log(f"[{VOL}] 资源补抓 ok={cnt['ok']} fail={cnt['fail']} {cnt['bytes']/1048576:.2f} MB")

# ---- 2) 缺失课文目录 + 其正文/资源 ----
body_jobs = []
for r in todo_entry:
    kind = r["类别"].replace("入口", "")
    lid = None
    for L in lessons:
        if L["tag"] == r["课序号"]:
            lid = L["lid"]
            break
    if not lid:
        continue
    path = r["源站路径"]
    b, st = get(path)
    if not b:
        log(f"   入口失败 {st} {path}")
        continue
    txt = decrypt(b)
    if not txt:
        log(f"   入口解密失败 {path}")
        continue
    L = BY_LID[lid]
    if kind == "dck":
        save(os.path.join(OUT, "词库", f"{L['tag']}_{safe(L['name'])}.json"), txt)
        save(os.path.join(OUT, "词库", "_原始密文", f"{L['tag']}_{safe(L['name'])}.enc.json"), b)
    else:
        save(os.path.join(OUT, "课文", f"{L['tag']}_{safe(L['name'])}_xxyy_tkw_1.json"), txt)
        save(os.path.join(OUT, "其它应用", "xxyy_tkw_1", f"{L['tag']}_{safe(L['name'])}.json"), txt)
        try:
            d = json.loads(txt)
        except Exception:
            d = {}
        for it in (d.get("id") or []):
            cid = str(it.get("id") or ""); gid = str(it.get("_id_group") or "")
            if cid and gid:
                body_jobs.append({"tag": L["tag"], "gid": gid, "cid": cid,
                                  "title": it.get("lesson_title") or it.get("display_name") or ""})
    log(f"   入口已补 {kind} {L['tag']} {L['name'][:20]}")

log(f"[{VOL}] 待补正文 {len(body_jobs)} 篇")
refs = []      # (kind_field, path, tag)
for jb in body_jobs:
    lp = os.path.join(OUT, "课文", "正文", jb["gid"], jb["cid"] + ".json")
    if not (os.path.exists(lp) and os.path.getsize(lp) > 0):
        b, st = get(f"{TK}/res/{jb['gid']}/{jb['cid']}/data.json")
        if not b:
            log(f"   正文失败 {st} {jb['gid']}/{jb['cid']}")
            fails.append([jb["tag"], f"{TK}/res/{jb['gid']}/{jb['cid']}/data.json", st])
            continue
        txt = decrypt(b)
        if not txt:
            log(f"   正文解密失败 {jb['gid']}/{jb['cid']}")
            continue
        save(lp, txt)
        new_rows.append([lp.replace(OUT + "\\", ""), f"{TK}/res/{jb['gid']}/{jb['cid']}/data.json", "课文正文"])
    else:
        txt = open(lp, encoding="utf-8").read()
    # 引用
    try:
        d = json.loads(txt)
    except Exception:
        continue
    L = [x for x in lessons if x["tag"] == jb["tag"]][0]
    tagdir = f"/h5_res_1/xxyy_dck_1/tag/{L['lid']}/"
    base = f"{TK}/res/{jb['gid']}/{jb['cid']}/"

    def walk(o, cur_base):
        if isinstance(o, dict):
            rp = o.get("rootPath") or o.get("basePath")
            if rp:
                cur_base = rp if rp.startswith("/") else cur_base
            for k, v in o.items():
                if isinstance(v, str) and ext_of(v) in DOC_EXT:
                    rel = v.strip()
                    if rel.startswith("/"):
                        refs.append((k, rel, jb["tag"]))
                    else:
                        for bs in [cur_base, DANCI, tagdir]:
                            refs.append((k, bs.rstrip("/") + "/" + rel, jb["tag"]))
                else:
                    walk(v, cur_base)
        elif isinstance(o, list):
            for v in o:
                walk(v, cur_base)

    walk(d, base)

# 去重下载
seen = set()
ok2 = 0
for k, path, tag in refs:
    if path in seen:
        continue
    seen.add(path)
    e = ext_of(path)
    if e not in DOC_EXT:
        continue
    kind = AUDIO_KIND.get(k) or IMG_KIND.get(k) or "其它"
    d = os.path.join(OUT, "音频" if e == ".mp3" else "图片", kind)
    lp = os.path.join(d, f"{tag}_{os.path.basename(path)}")
    if os.path.exists(lp) and os.path.getsize(lp) > 200:
        continue
    b, st = get(path)
    if b:
        save(lp, b); ok2 += 1; cnt["bytes"] += len(b)
        new_rows.append([lp.replace(OUT + "\\", ""), path, kind])
    else:
        fails.append([tag, path, st])
log(f"[{VOL}] 新正文引用补抓 ok={ok2}/{len(seen)}")

# ---- 3) 追加清单 ----
if new_rows:
    p = os.path.join(OUT, "清单.csv")
    old = list(csv.reader(open(p, encoding="utf-8-sig"))) if os.path.exists(p) else [["本地相对路径", "源站路径", "类型"]]
    have = {tuple(r) for r in old[1:]}
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(old[0])
        for r in old[1:]:
            w.writerow(r)
        for r in new_rows:
            if tuple(r) not in have:
                w.writerow(r)
log(f"[{VOL}] 清单追加 {len(new_rows)} 行")

json.dump({"vol": VOL, "补抓ok": cnt["ok"], "补抓fail": cnt["fail"], "新正文引用ok": ok2,
           "字节": cnt["bytes"], "失败": fails[:200]},
          open(os.path.join(VD, f"repair_{VOL}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
log(f"[{VOL}] 修复完成 {json.dumps({'ok': cnt['ok'], 'fail': cnt['fail'], 'bytes': cnt['bytes'], 'refs': ok2}, ensure_ascii=False)}")
