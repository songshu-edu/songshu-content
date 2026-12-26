# -*- coding: utf-8 -*-
"""
新概念英语（优学高手）H5 资源整册抓取
用法: python x10_harvest.py 新概念一 8537768624358096996
只抓文本(json)/音频(mp3)/图片(jpg,png)；视频(.mp4)只登记清单不下载。
可重复运行，已存在文件跳过。
"""
import os, sys, json, re, ssl, time, base64, csv, threading, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
try:
    import requests
    from requests.adapters import HTTPAdapter
    import urllib3
    urllib3.disable_warnings()
except Exception:
    requests = None

VOL = sys.argv[1]
BID = sys.argv[2]
ROOT = r"D:\YxgsCapture\新概念"
OUT = os.path.join(ROOT, f"{VOL}-{BID}")
TREE = rf"D:\YxgsCapture\_xgn\tree_{VOL}.json"
CDN = "https://l1rss.czbanbantong.com"
WWW = "https://www.youxuegaoshou.com"
DANCI = "/h5_res_1/xxyy_dancijichuku_1/res/"
TK = "/h5_res_1/xxyy_tkw_1"
S = "4e8759c58fdb413dcc2c243eebab91f6"

APPS = ["xxyy_dck_1", "xxyy_tkw_1", "xxyy_dkw_2", "xxyy_kwsb_1", "xxyy_dckp_1",
        "xxyy_dcyx_1", "xxyy_kwyx_1", "xxyy_dcgg_1", "xiaoxueyingyu_dancitingxie_1", "paper"]

SUB = ["词库", "课文", "音频", "图片", "练习", "目录树", "其它应用"]
for s in SUB:
    os.makedirs(os.path.join(OUT, s), exist_ok=True)

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0"}
lock = threading.RLock()
LOG = open(os.path.join(OUT, "_harvest.log"), "a", encoding="utf-8")


def log(*a):
    msg = " ".join(str(x) for x in a)
    with lock:
        LOG.write(msg + "\n")
        LOG.flush()


# ---------------- 网络 ----------------
_tl = threading.local()


def _sess():
    s = getattr(_tl, "s", None)
    if s is None:
        s = requests.Session()
        ad = HTTPAdapter(pool_connections=8, pool_maxsize=16, max_retries=0)
        s.mount("https://", ad)
        s.mount("http://", ad)
        s.headers.update(UA)
        _tl.s = s
    return s


_slow = []


def fetch(path, tries=2, timeout=25):
    """path 以 / 开头，相对 CDN"""
    if not path:
        return None
    if not path.startswith("/"):
        path = "/" + path
    url = CDN + urllib.parse.quote(path, safe="/%:")
    for i in range(tries):
        t0 = time.time()
        try:
            r = _sess().get(url, timeout=(5, timeout), verify=False)
            if r.status_code == 404:
                return None
            if r.status_code == 200:
                return r.content
            time.sleep(0.3 * (i + 1))
        except Exception:
            dt = time.time() - t0
            if dt > 5 and len(_slow) < 40:
                _slow.append((round(dt, 1), path[:110]))
            time.sleep(0.3 * (i + 1))
    return None


def fetch_any(paths, timeout=25):
    """依次尝试多个候选绝对路径，返回 (bytes, 命中的path)"""
    for p in paths:
        b = fetch(p, timeout=timeout)
        if b:
            return b, p
    return None, None


def decrypt(raw):
    if not raw:
        return None
    t = raw.decode("utf-8", "ignore").strip()
    if t[:1] in "{[":
        return t
    b = raw.strip()
    try:
        ct = base64.b64decode(b)
    except Exception:
        return None
    for off in range(20):
        try:
            pt = AES.new((S[off:] + S[:off]).encode(), AES.MODE_ECB).decrypt(ct)
            pt = pt[:-pt[-1]]
            s = pt.decode("utf-8")
            if s.lstrip()[:1] in "{[":
                return s
        except Exception:
            pass
    return None


def save(fp, data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    tmp = fp + ".part"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, fp)


def safe(s, n=26):
    return re.sub(r'[\\/:*?"<>|\r\n\t]', "_", str(s or "")).strip()[:n]


# ---------------- 目录树 ----------------
def kids(n):
    return n.get("childList") or []


tree = json.load(open(TREE, encoding="utf-8"))
root = tree["data"]
shutil_tree = os.path.join(OUT, "目录树", f"tree_{VOL}.json")
save(shutil_tree, json.dumps(tree, ensure_ascii=False, indent=1))

groups = kids(root)                      # lv1 大组
lessons = []                             # (seq, group, lid, name)
seq = 0
for g in groups:
    for l in kids(g):
        seq += 1
        lessons.append({"seq": seq, "tag": f"{seq:03d}", "group": (g.get("name") or "").strip(),
                        "gid": str(g.get("id")), "lid": str(l.get("id")), "name": (l.get("name") or "").strip(),
                        "apps": [(c.get("name") or "").strip() + "|" + (c.get("note") or "") for c in kids(l)]})
log(f"[{VOL}] 大组 {len(groups)} 个，课 {len(lessons)} 节")
if len(sys.argv) > 3:
    lessons = lessons[:int(sys.argv[3])]
    log(f"[{VOL}] 测试模式：只跑前 {len(lessons)} 课")

manifest = {"vol": VOL, "bookId": BID, "groups": [{"name": (g.get('name') or '').strip(), "id": str(g.get('id')),
                                                   "lessons": sum(1 for l in lessons if str(l['gid']) == str(g.get('id')))}
                                                  for g in groups],
            "lessons": lessons}
save(os.path.join(OUT, "目录树", "课程清单.json"), json.dumps(manifest, ensure_ascii=False, indent=1))
with open(os.path.join(OUT, "目录树", "课程清单.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "大组", "课节点id", "课名", "模块清单"])
    for l in lessons:
        w.writerow([l["seq"], l["group"], l["lid"], l["name"], " ; ".join(l["apps"])])

# ---------------- 资源清单收集 ----------------
AUDIO_KIND = {"wordMp3": "词音", "explainMp3": "释义", "ljMp3": "例句", "dpMp3": "搭配",
              "jcljMp3": "教材例句", "single_audio": "课文逐句", "translation_audio": "课文译音",
              "bilingualMp3": "课文双语", "zhMp3": "课文中文", "unitAudio": "单元音"}
IMG_KIND = {"picJpg": "词图", "imgOptions": "干扰图", "role_img": "角色图", "wordVideoCover": "封面",
            "unitMap": "单元图", "zhujiPng": "助记图"}
VIDEO_FIELDS = {"wordVideo", "video"}
DOC_EXT = (".mp3", ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg")
VID_EXT = (".mp4", ".m3u8")


def ext_of(p):
    return os.path.splitext(str(p).split("?")[0])[1].lower()


class Collector:
    def __init__(self):
        self.tasks = {}      # localpath -> (cand_paths, kind, cat, src_rel)
        self.videos = []     # (lesson, field, rel)
        self.by_url = {}

    def add(self, rel, field, lesson, cands, cat):
        if not rel or not isinstance(rel, str):
            return
        rel = rel.strip()
        if not rel or rel.startswith("http"):
            return
        e = ext_of(rel)
        if e in VID_EXT or field in VIDEO_FIELDS:
            self.videos.append((f"{lesson['seq']:03d}", lesson["lid"], lesson["name"], field, rel))
            return
        if e not in DOC_EXT and e != ".json":
            return
        key = rel if rel.startswith("/") else (cands[0] if cands else rel)
        if key in self.by_url:
            return
        self.by_url[key] = True
        kind = AUDIO_KIND.get(field) or IMG_KIND.get(field)
        if not kind:
            if re.match(r"^explain\d+Mp3$", field) or field.endswith("Mp3") or field.endswith("_audio"):
                kind = "听默写释义" if re.match(r"^explain\d+Mp3$", field) else "其它"
            else:
                kind = "其它"
        base_cat = "音频" if e == ".mp3" else ("图片" if e in (".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg") else "其它")
        bn = os.path.basename(rel.split("?")[0])
        lp = os.path.join(OUT, base_cat, kind, f"{lesson['tag']}_{bn}")
        if lp in self.tasks:
            return
        self.tasks[lp] = (cands, kind, base_cat, rel)


def walk_refs(o, base_dir, cands_default, lesson, col, field_hint=""):
    """递归遍历，凡字符串带文件扩展名即登记；最近祖先 rootPath 作为候选基址"""
    if isinstance(o, dict):
        rp = o.get("rootPath") or o.get("basePath")
        cand_here = cands_default
        if rp:
            cand_here = [rp] + [c for c in cands_default if c != rp]
        for k, v in o.items():
            if isinstance(v, str):
                e = ext_of(v)
                if e and (e in DOC_EXT or e in VID_EXT):
                    rel = v.strip()
                    if rel.startswith("/"):
                        col.add(rel, k, lesson, [""], "")
                    else:
                        cands = [b.rstrip("/") + "/" + rel for b in cand_here]
                        col.add(rel, k, lesson, cands, "")
            else:
                walk_refs(v, base_dir, cand_here, lesson, col, k)
    elif isinstance(o, list):
        for v in o:
            walk_refs(v, base_dir, cands_default, lesson, col, field_hint)


col = Collector()
docs = []        # 需要落盘的 pdf / 练习
app_stat = {}    # (seq, app) -> size
tkw_jobs = []    # (lesson, gid, cid)

log(f"[{VOL}] ---- 阶段1/3：抓各课 H5 data.json ----")
prog = {"n": 0}


def do_lesson(lesson):
    lid = lesson["lid"]
    seq = lesson["seq"]
    stag = lesson["tag"]
    hit = []
    for app in APPS:
        raw = fetch(f"/h5_res_1/{app}/tag/{lid}/data.json")
        if not raw:
            continue
        s = decrypt(raw)
        if not s:   # 可能是响应被截断，再取一次
            raw = fetch(f"/h5_res_1/{app}/tag/{lid}/data.json")
            s = decrypt(raw) if raw else None
        if not s:
            with lock:
                log(f"   !! {stag} {app} 解密失败 len={len(raw or b'')}")
            continue
        hit.append(app)
        with lock:
            app_stat[f"{stag}|{app}"] = len(raw)
        try:
            d = json.loads(s)
        except Exception:
            continue
        sub = os.path.join(OUT, "其它应用", app)
        save(os.path.join(sub, f"{stag}_{safe(lesson['name'])}.json"), s)
        if app == "xxyy_dck_1":
            save(os.path.join(OUT, "词库", f"{stag}_{safe(lesson['name'])}.json"), s)
            save(os.path.join(OUT, "词库", "_原始密文", f"{stag}_{safe(lesson['name'])}.enc.json"), raw)
            # pdf 抄默单
            pdf = d.get("pdf")
            if pdf:
                docs.append((f"{stag}_{safe(lesson['name'])}.pdf", pdf))
            # 提分练
            tagdir = (d.get("data") or {}).get("rootPath") or f"/h5_res_1/xxyy_dck_1/tag/{lid}/"
            tl = tagdir.rstrip("/") + "/tifenlian.json"
            tb = fetch(tl)
            if tb:
                ts = decrypt(tb)
                save(os.path.join(OUT, "练习", f"{stag}_{safe(lesson['name'])}_提分练.json"), ts or tb)
                if ts:
                    try:
                        walk_refs(json.loads(ts), tagdir, [tagdir, DANCI], lesson, col)
                    except Exception:
                        pass
        if app in ("xxyy_tkw_1", "xxyy_dkw_2"):
            save(os.path.join(OUT, "课文", f"{stag}_{safe(lesson['name'])}_{app}.json"), s)
        # 引用收集（课文 tkw 目录里的 lessions 只是正文的副本，正文会单独抓，避免重复/错基址 404）
        defaults = [DANCI, f"/h5_res_1/{app}/tag/{lid}/", f"/h5_res_1/{app}/res/"]
        if app == "xxyy_dck_1":
            defaults = [DANCI, (d.get("data") or {}).get("rootPath") or f"/h5_res_1/{app}/tag/{lid}/"]
        if app != "xxyy_tkw_1":
            walk_refs(d, "", defaults, lesson, col)
        # 课文正文任务（tkw 目录里 id[] 含 _id_group 与 id）
        if app == "xxyy_tkw_1":
            for it in (d.get("id") or []):
                cid = str(it.get("id") or "")
                g = str(it.get("_id_group") or "")
                if cid and g and not any(t[2] == cid for t in tkw_jobs):
                    tkw_jobs.append((lesson, g, cid, it))
    with lock:
        prog["n"] += 1
        if prog["n"] % 10 == 0:
            log(f"   进度 {prog['n']}/{len(lessons)} 课，资源清单 {len(col.tasks)} 项")


t0 = time.time()
with ThreadPoolExecutor(8) as ex:
    list(ex.map(do_lesson, lessons))
log(f"[{VOL}] data.json 完成 {prog['n']}/{len(lessons)} 课，命中应用 {len(app_stat)} 个，耗时 {time.time()-t0:.0f}s")

# ---------------- 课文正文 ----------------
log(f"[{VOL}] ---- 阶段2/3：抓课文正文（{len(tkw_jobs)} 篇） ----")
tkw_ok, tkw_fail = [], []


def do_body(job):
    lesson, g, cid, it = job
    pseudo = dict(lesson)
    pseudo["tag"] = f"{lesson['tag']}_{g}_{cid}"
    base = f"{TK}/res/{g}/{cid}/"
    raw = fetch(base + "data.json")
    if not raw:
        with lock:
            tkw_fail.append((lesson["seq"], lesson["lid"], g, cid, it.get("title") or it.get("lesson_title")))
        return
    s = decrypt(raw)
    if not s:
        with lock:
            tkw_fail.append((lesson["seq"], lesson["lid"], g, cid, "解密失败"))
        return
    save(os.path.join(OUT, "课文", "正文", f"{safe(str(g),10)}", f"{cid}.json"), s)
    try:
        d = json.loads(s)
    except Exception:
        return
    with lock:
        tkw_ok.append((lesson["seq"], g, cid))
    walk_refs(d, base, [base, DANCI], pseudo, col)


with ThreadPoolExecutor(10) as ex:
    list(ex.map(do_body, tkw_jobs))
log(f"[{VOL}] 课文正文 OK={len(tkw_ok)} FAIL={len(tkw_fail)}")

# ---------------- 下载 ----------------
if len(sys.argv) > 4 and sys.argv[4] == "probe":
    from collections import Counter
    log(f"[探测] 任务 {len(col.tasks)} 项，开始单次探测")
    rows = []

    def probe(item):
        lp, (cands, kind, cat, rel) = item
        seq = [rel] if rel.startswith("/") else cands
        t0 = time.time()
        st = None
        for p in seq:
            try:
                r = _sess().get(CDN + urllib.parse.quote(p if p.startswith("/") else "/" + p, safe="/%:"),
                                timeout=(4, 6), verify=False)
                if r.status_code == 200:
                    st = ("200", p, len(r.content))
                    break
                st = (str(r.status_code), p, 0)
            except Exception as e:
                st = (type(e).__name__, p, 0)
        return (lp, rel, kind, st[0], st[1], round(time.time() - t0, 2), st[2])

    with ThreadPoolExecutor(16) as ex:
        rows = list(ex.map(probe, list(col.tasks.items())))
    c = Counter(r[3] for r in rows)
    log(f"[探测] 结果分布 {dict(c)}")
    slow = sorted(rows, key=lambda r: -r[5])[:15]
    for r in slow:
        log(f"   慢 {r[5]}s {r[3]} {r[1][:80]}")
    json.dump(rows, open(os.path.join(OUT, "_probe.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(0)

log(f"[{VOL}] ---- 阶段3/3：下载资源（{len(col.tasks)} 项） ----")
cnt = {"ok": 0, "skip": 0, "fail": 0, "bytes": 0}
manifest_rows = []
fails = []
DL_T0 = time.time()


def dl(item):
    lp, (cands, kind, cat, rel) = item
    if os.path.exists(lp) and os.path.getsize(lp) > 200:
        with lock:
            cnt["skip"] += 1
            manifest_rows.append((lp.replace(OUT + "\\", ""), cands[0] if cands else rel, kind))
        return
    path = cands[0] if cands else rel
    if rel.startswith("/"):
        b = fetch(rel)
        path = rel
    else:
        b, path = fetch_any(cands)
    if not b:
        with lock:
            cnt["fail"] += 1
            fails.append((lp, rel, cands[:2]))
        return
    try:
        save(lp, b)
        with lock:
            cnt["ok"] += 1
            cnt["bytes"] += len(b)
            manifest_rows.append((lp.replace(OUT + "\\", ""), path, kind))
            if (cnt["ok"] + cnt["skip"]) % 200 == 0:
                el = time.time() - DL_T0
                log(f"   {cnt['ok']+cnt['skip']}/{len(col.tasks)}  {cnt['bytes']/1048576:.1f} MB  fail={cnt['fail']}  {el:.0f}s")
    except Exception as e:
        with lock:
            cnt["fail"] += 1
            fails.append((lp, rel, str(e)[:40]))


t0 = time.time()
with ThreadPoolExecutor(12) as ex:
    list(ex.map(dl, list(col.tasks.items())))
todo2 = [(k, v) for k, v in col.tasks.items() if not (os.path.exists(k) and os.path.getsize(k) > 200)]
if todo2:
    log(f"   二轮补抓 {len(todo2)} 项")
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(dl, todo2))
log(f"[{VOL}] 下载完成 ok={cnt['ok']} skip={cnt['skip']} fail={cnt['fail']} {cnt['bytes']/1048576:.1f} MB 耗时 {time.time()-t0:.0f}s")
if _slow:
    log(f"   慢请求样例 {len(_slow)} 条: " + json.dumps(_slow[:10], ensure_ascii=False))

# ---------------- PDF 抄默单 ----------------
log(f"[{VOL}] ---- PDF 抄默单 {len(docs)} 份 ----")
pdf_ok = 0
for nm, p in docs:
    fp = os.path.join(OUT, "练习", "抄默单", nm)
    if os.path.exists(fp):
        pdf_ok += 1
        continue
    url = p if p.startswith("http") else WWW + (p if p.startswith("/") else "/" + p)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60, context=ctx) as r:
            save(fp, r.read())
        pdf_ok += 1
    except Exception as e:
        log(f"   PDF失败 {nm} {type(e).__name__}")
log(f"[{VOL}] PDF ok={pdf_ok}/{len(docs)}")

# ---------------- 清单导出 ----------------
with open(os.path.join(OUT, "清单.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["本地相对路径", "源站路径", "类型"])
    for row in sorted(set(manifest_rows)):
        w.writerow(row)
with open(os.path.join(OUT, "待抓视频清单.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["课序号", "课id", "课名", "字段", "源路径"])
    for r in col.videos:
        w.writerow(r)
with open(os.path.join(OUT, "_缺口.json"), "w", encoding="utf-8") as f:
    json.dump({"lesson_apps": app_stat, "tkw_ok": len(tkw_ok), "tkw_fail": tkw_fail,
               "dl_fail": [[a, b, c] for a, b, c in fails],
               "pdf": [len(docs), pdf_ok]}, f, ensure_ascii=False, indent=1)

stat = {"vol": VOL, "bookId": BID, "lessons": len(lessons), "tkw_target": len(tkw_jobs),
        "tkw_ok": len(tkw_ok), "tkw_fail": len(tkw_fail), "files_ok": cnt["ok"], "files_skip": cnt["skip"],
        "files_fail": cnt["fail"], "bytes": cnt["bytes"], "video_refs": len(col.videos),
        "pdf": [len(docs), pdf_ok], "apps": len(app_stat)}
save(os.path.join(OUT, "_stat.json"), json.dumps(stat, ensure_ascii=False, indent=1))
log(f"[{VOL}] 全部完成: {json.dumps(stat, ensure_ascii=False)}")
