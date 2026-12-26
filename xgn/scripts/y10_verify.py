# -*- coding: utf-8 -*-
"""
第1步 独立复核（H5 两册）：不信任既有缺口清单，重新对源站逐条探测
用法: python y10_verify.py 新概念一 8537768624358096996
产出: D:\YxgsCapture\新概念\_复核\verify_<VOL>.json / .csv
"""
import os, sys, json, csv, time, re, urllib.parse, threading
import requests
from requests.adapters import HTTPAdapter
import urllib3
urllib3.disable_warnings()

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
VOL = sys.argv[1]; BID = sys.argv[2]
ROOT = r"D:\YxgsCapture\新概念"
_cands = [f"{VOL}-{BID}", f"{VOL.replace('new', '')}-{BID}"]
OUT = next((os.path.join(ROOT, c) for c in _cands if os.path.isdir(os.path.join(ROOT, c))), os.path.join(ROOT, _cands[0]))
VD = os.path.join(ROOT, "_复核"); os.makedirs(VD, exist_ok=True)
TREE = rf"D:\YxgsCapture\_xgn\tree_{VOL}.json"

MIRRORS = ["https://l1rss.czbanbantong.com", "https://vfs.czbanbantong.com", "https://ncp.czbanbantong.com"]
UA_A = "Mozilla/5.0"
UA_B = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
DANCI = "/h5_res_1/xxyy_dancijichuku_1/res/"
TK = "/h5_res_1/xxyy_tkw_1"
WWW = "https://www.youxuegaoshou.com"

lock = threading.Lock()
LOG = open(os.path.join(VD, f"verify_{VOL}.log"), "a", encoding="utf-8")


def log(*a):
    m = " ".join(str(x) for x in a)
    with lock:
        LOG.write(m + "\n"); LOG.flush()
        print(m, flush=True)


_tl = threading.local()


def sess():
    s = getattr(_tl, "s", None)
    if s is None:
        s = requests.Session()
        s.mount("https://", HTTPAdapter(pool_connections=8, pool_maxsize=32))
        _tl.s = s
    return s


def q(p):
    if not p.startswith("/"):
        p = "/" + p
    return urllib.parse.quote(p, safe="/%:")


def probe(path, ua=UA_A, mirror=0, tries=2, rng=True):
    """返回 (status, bytes_hint)；status 为 int 或 'ERR:xxx'"""
    url = MIRRORS[mirror] + q(path)
    h = {"User-Agent": ua}
    if rng:
        h["Range"] = "bytes=0-0"
    for i in range(tries):
        try:
            r = sess().get(url, headers=h, timeout=(6, 20), verify=False, stream=True, allow_redirects=True)
            code = r.status_code
            try:
                r.raw.read(1, decode_content=False)
            except Exception:
                pass
            r.close()
            if code in (200, 206):
                return code, ""
            if code == 404:
                return 404, ""
            time.sleep(0.4 * (i + 1))
            last = code
        except Exception as e:
            last = "ERR:" + type(e).__name__
            time.sleep(0.4 * (i + 1))
    return last, ""


def probe_deep(path):
    """多镜像 + 双 UA 复测；返回 [(mirror, ua_tag, status), ...]"""
    res = []
    for mi in range(len(MIRRORS)):
        st, _ = probe(path, UA_A, mi)
        res.append((mi, "UA_A", st))
        if st in (200, 206):
            break
        st2, _ = probe(path, UA_B, mi)
        res.append((mi, "UA_B", st2))
        if st2 in (200, 206):
            break
    return res


# ---------- 1. 本地索引：源站URL -> 本地相对路径 ----------
idx = {}
lp_csv = os.path.join(OUT, "清单.csv")
if os.path.exists(lp_csv):
    for r in csv.DictReader(open(lp_csv, encoding="utf-8-sig")):
        src = r.get("源站路径") or ""
        loc = r.get("本地相对路径") or ""
        if not src or not loc:
            continue
        if not src.startswith("/"):
            src = "/" + src
        fp = os.path.join(OUT, loc)
        if os.path.exists(fp) and os.path.getsize(fp) > 0:
            idx[src] = loc


def has(path):
    """本地是否有该源站路径对应文件"""
    p = path if path.startswith("/") else "/" + path
    return idx.get(p)


# 内容级索引：音频/图片 下每个叶子目录的文件名（去掉 3 位课序号前缀）
# 说明：清单.csv 里 jclj 类记录的"源站路径"记的是第一候选基址(DANCI)，与实际命中的 tag 目录不一致，
# 所以不能只看清单，还要按"课序号_文件名"和"文件名"两级兜底判断。
NAME_LEAF = {}     # (类别, 叶子目录) -> set(去前缀文件名)
NAME_ALL = set()
for cat in ("音频", "图片"):
    cd = os.path.join(OUT, cat)
    if not os.path.isdir(cd):
        continue
    for leaf in os.listdir(cd):
        ld = os.path.join(cd, leaf)
        if not os.path.isdir(ld):
            continue
        st = set()
        for f in os.listdir(ld):
            b = re.sub(r"^\d{3}_", "", f)
            st.add(b); NAME_ALL.add(b)
        NAME_LEAF[(cat, leaf)] = st


def local_state(path, cat, leaf):
    """返回 url / content / missing"""
    p = path if path.startswith("/") else "/" + path
    if idx.get(p):
        return "url"
    b = os.path.basename(p.split("?")[0])
    if b in NAME_LEAF.get((cat, leaf), set()):
        return "content"
    return "missing"


CAT_OF = {}
AUDIO_LEAF = {"wordMp3": "词音", "explainMp3": "释义", "ljMp3": "例句", "dpMp3": "搭配",
              "jcljMp3": "教材例句", "jcdpMp3": "搭配", "single_audio": "课文逐句", "translation_audio": "课文译音"}
IMG_LEAF = {"picJpg": "词图", "imgOptions": "干扰图", "role_img": "角色图", "wordVideoCover": "封面"}
for k in ("wordMp3", "explainMp3", "ljMp3", "dpMp3", "jcljMp3", "jcdpMp3", "single_audio", "translation_audio"):
    CAT_OF[k] = ("音频", AUDIO_LEAF.get(k, "其它"))
for k in ("picJpg", "imgOptions", "role_img", "wordVideoCover"):
    CAT_OF[k] = ("图片", IMG_LEAF.get(k, "其它"))


# ---------- 2. 目录树 ----------
tree = json.load(open(TREE, encoding="utf-8"))
root = tree["data"]


def kids(n):
    return n.get("childList") or []


lessons = []
seq = 0
for g in kids(root):
    for l in kids(g):
        seq += 1
        lessons.append({"seq": seq, "tag": f"{seq:03d}", "gid": str(g.get("id")), "lid": str(l.get("id")),
                        "name": (l.get("name") or "").strip(),
                        "apps": [(c.get("name") or "").strip() for c in kids(l)]})
log(f"[{VOL}] 课节点 {len(lessons)}")

# ---------- 3. 三类入口 + 正文 ----------
ent_rows = []      # 课级入口探测
body_rows = []     # 正文探测
probe_jobs = []    # (kind, 课tag, lid, path)

for L in lessons:
    probe_jobs.append(("dck", L["tag"], L["lid"], f"/h5_res_1/xxyy_dck_1/tag/{L['lid']}/data.json"))
    probe_jobs.append(("tkw", L["tag"], L["lid"], f"/h5_res_1/xxyy_tkw_1/tag/{L['lid']}/data.json"))


def do_entry(job):
    kind, tag, lid, path = job
    loc = os.path.join(OUT, "词库" if kind == "dck" else "课文",
                       f"{tag}_" + "" )  # 具体文件名后置判断
    st, _ = probe(path)
    return {"kind": kind, "tag": tag, "lid": lid, "path": path, "http": st}


t0 = time.time()
from concurrent.futures import ThreadPoolExecutor
ent = list(ThreadPoolExecutor(20).map(do_entry, probe_jobs))
# 本地文件判断（按 tag 前缀匹配目录）
def local_has_prefix(sub, tag):
    d = os.path.join(OUT, sub)
    if not os.path.isdir(d):
        return ""
    for f in os.listdir(d):
        if f.startswith(tag + "_") and f.endswith(".json"):
            return f
    return ""


for e in ent:
    sub = "词库" if e["kind"] == "dck" else "课文"
    lf = local_has_prefix(sub, e["tag"]) if e["kind"] == "dck" else ""
    if e["kind"] == "tkw":
        lf = ""
        d = os.path.join(OUT, "课文")
        cand = [f for f in os.listdir(d) if f.startswith(e["tag"] + "_") and "xxyy_tkw_1" in f] if os.path.isdir(d) else []
        lf = cand[0] if cand else ""
    ent_rows.append({**e, "local": lf})
log(f"  入口探测 {len(ent_rows)} 条，耗时 {time.time()-t0:.0f}s")

# 正文任务：从本地 tkw 目录取 id[]
bodies = []
for L in lessons:
    d = os.path.join(OUT, "课文")
    cand = [f for f in os.listdir(d) if f.startswith(L["tag"] + "_") and "xxyy_tkw_1" in f] if os.path.isdir(d) else []
    if not cand:
        continue
    try:
        dk = json.load(open(os.path.join(d, cand[0]), encoding="utf-8"))
    except Exception:
        continue
    for it in (dk.get("id") or []):
        cid = str(it.get("id") or ""); gid = str(it.get("_id_group") or "")
        if not (cid and gid):
            continue
        bodies.append({"tag": L["tag"], "lid": L["lid"], "gid": gid, "cid": cid,
                       "title": it.get("lesson_title") or it.get("display_name") or "",
                       "path": f"{TK}/res/{gid}/{cid}/data.json"})
seen = set(); ub = []
for b in bodies:
    k = (b["gid"], b["cid"])
    if k in seen: continue
    seen.add(k); ub.append(b)
log(f"  正文目标 {len(ub)} 篇（去重后）")


def do_body(b):
    st, _ = probe(b["path"])
    lp = os.path.join(OUT, "课文", "正文", b["gid"], b["cid"] + ".json")
    return {**b, "http": st, "local_ok": os.path.exists(lp) and os.path.getsize(lp) > 0}


t0 = time.time()
body_rows = list(ThreadPoolExecutor(20).map(do_body, ub))
log(f"  正文探测完成，耗时 {time.time()-t0:.0f}s")

# ---------- 4. 词条资源逐条拼 URL ----------
word_urls = {}   # 源站path -> {"refs":[课tag], "kind":..}
word_missing = []


def add_url(path, tag, kind):
    p = path if path.startswith("/") else "/" + path
    if p in word_urls:
        if tag not in word_urls[p]["tags"]:
            word_urls[p]["tags"].append(tag)
        return
    word_urls[p] = {"tags": [tag], "kind": kind}


LIST_FIELD = {"ljs": "ljMp3", "dps": "dpMp3", "jcljs": "jcljMp3", "jcdps": "jcdpMp3", "jcdp": "jcdpMp3"}
n_words = 0
for L in lessons:
    d = os.path.join(OUT, "词库")
    cand = [f for f in os.listdir(d) if f.startswith(L["tag"] + "_") and f.endswith(".json")] if os.path.isdir(d) else []
    if not cand:
        continue
    try:
        w = json.load(open(os.path.join(d, sorted(cand)[0]), encoding="utf-8"))
    except Exception:
        continue
    tagdir = f"/h5_res_1/xxyy_dck_1/tag/{L['lid']}/"
    for wd in (w.get("words") or []):
        n_words += 1
        for k, v in wd.items():
            if isinstance(v, str) and re.search(r"\.(mp3|jpg|jpeg|png)$", v, re.I):
                base = tagdir if k.startswith(("jclj", "jcdp")) else DANCI
                add_url(base + v.strip().lstrip("/"), L["tag"], k)
            elif isinstance(v, list):
                for it in v:
                    if isinstance(it, dict):
                        for kk, vv in it.items():
                            if isinstance(vv, str) and re.search(r"\.(mp3|jpg|jpeg|png)$", vv, re.I):
                                base = tagdir if kk.startswith(("jclj", "jcdp")) else DANCI
                                add_url(base + vv.strip().lstrip("/"), L["tag"], kk)
log(f"  词条 {n_words} 个，去重资源 URL {len(word_urls)} 条")


def do_wurl(item):
    p, meta = item
    cat, leaf = CAT_OF.get(meta["kind"], ("音频", "其它"))
    stt = local_state(p, cat, leaf)
    st, _ = probe(p)
    return {"path": p, "kind": meta["kind"], "tags": meta["tags"][:3], "http": st, "local": "" if stt == "missing" else stt,
                "state": stt}


t0 = time.time()
wrows = list(ThreadPoolExecutor(24).map(do_wurl, list(word_urls.items())))
log(f"  词条资源探测完成 {len(wrows)}，耗时 {time.time()-t0:.0f}s")

# ---------- 5. 提分练 / 抄默单 ----------
tf_rows = []
for L in lessons:
    d = os.path.join(OUT, "词库")
    cand = [f for f in os.listdir(d) if f.startswith(L["tag"] + "_") and f.endswith(".json")] if os.path.isdir(d) else []
    if not cand:
        continue
    fn = sorted(cand)[0]
    lp = os.path.join(d, fn)
    try:
        w = json.load(open(lp, encoding="utf-8"))
    except Exception:
        continue
    tagdir = (w.get("data") or {}).get("rootPath") or f"/h5_res_1/xxyy_dck_1/tag/{L['lid']}/"
    tf_rows.append({"tag": L["tag"], "lid": L["lid"], "kind": "tifenlian",
                    "path": tagdir.rstrip("/") + "/tifenlian.json",
                    "local_ok": os.path.exists(os.path.join(OUT, "练习", f"{L['tag']}_{fn[len(L['tag'])+1:-5]}_提分练.json"))})
    pdf = w.get("pdf")
    if pdf:
        tf_rows.append({"tag": L["tag"], "lid": L["lid"], "kind": "pdf",
                        "path": ("/" + pdf.lstrip("/")) if not pdf.startswith("http") else pdf,
                        "local_ok": os.path.exists(os.path.join(OUT, "练习", "抄默单", f"{L['tag']}_{fn[len(L['tag'])+1:-5]}.pdf"))})


def do_tf(r):
    if r["path"].startswith("http"):
        return {**r, "http": "EXT"}
    st, _ = probe(r["path"])
    return {**r, "http": st}


t0 = time.time()
tf_rows2 = list(ThreadPoolExecutor(16).map(do_tf, tf_rows))
log(f"  提分练/抄默单探测 {len(tf_rows2)} 条，耗时 {time.time()-t0:.0f}s")

# PDF 走 www 域名单独探
for r in tf_rows2:
    if r["kind"] == "pdf":
        try:
            rr = sess().get(WWW + q(r["path"]), headers={"User-Agent": UA_A, "Range": "bytes=0-0"},
                            timeout=(6, 25), verify=False, stream=True)
            r["http"] = rr.status_code
            rr.close()
        except Exception as e:
            r["http"] = "ERR:" + type(e).__name__

# ---------- 6. 汇总 ----------
def summ(rows, key_http="http"):
    from collections import Counter
    return dict(Counter(str(r.get(key_http)) for r in rows))


miss_word = [r for r in wrows if r["state"] == "missing"]
miss_word_src_ok = [r for r in miss_word if str(r["http"]) in ("200", "206")]
miss_word_src_404 = [r for r in miss_word if str(r["http"]) == "404"]

res = {
    "vol": VOL, "bookId": BID, "lessons": len(lessons),
    "入口": {"分布": summ(ent_rows), "无本地词库但源站有": [r for r in ent_rows if r["kind"] == "dck" and str(r["http"]) in ("200", "206") and not r["local"]][:50],
             "无本地课文目录但源站有": [r for r in ent_rows if r["kind"] == "tkw" and str(r["http"]) in ("200", "206") and not r["local"]][:50],
             "源站无词库课数": sum(1 for r in ent_rows if r["kind"] == "dck" and str(r["http"]) == "404"),
             "源站无课文目录课数": sum(1 for r in ent_rows if r["kind"] == "tkw" and str(r["http"]) == "404"),
             "源站有词库本地也有的课数": sum(1 for r in ent_rows if r["kind"] == "dck" and str(r["http"]) in ("200", "206") and r["local"])},
    "正文": {"目标": len(body_rows), "分布": summ(body_rows),
             "本地缺失且源站在": [r for r in body_rows if not r["local_ok"] and str(r["http"]) in ("200", "206")],
             "本地缺失源站404": [r for r in body_rows if not r["local_ok"] and str(r["http"]) == "404"],
             "源站有但本地有": sum(1 for r in body_rows if r["local_ok"] and str(r["http"]) in ("200", "206"))},
    "词条资源": {"词条数": n_words, "URL数": len(wrows), "分布": summ(wrows),
                 "本地对应_清单精确": sum(1 for r in wrows if r["state"] == "url"),
                 "本地对应_内容级": sum(1 for r in wrows if r["state"] == "content"),
                 "本地缺失": len(miss_word), "本地缺失且源站可下": len(miss_word_src_ok),
                 "本地缺失且源站404": len(miss_word_src_404),
                 "本地有但源站404": sum(1 for r in wrows if r["local"] and str(r["http"]) == "404")},
    "提分练抄默单": {"分布": summ(tf_rows2),
                     "源站有本地无": [r for r in tf_rows2 if str(r["http"]) in ("200", "206") and not r["local_ok"]]},
}
json.dump(res, open(os.path.join(VD, f"verify_{VOL}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)

# 明细 CSV
with open(os.path.join(VD, f"verify_{VOL}_缺失明细.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["类别", "课序号", "源站路径", "HTTP", "本地文件", "说明"])
    for r in body_rows:
        if not r["local_ok"]:
            w.writerow(["课文正文", r["tag"], r["path"], r["http"], "", r["title"]])
    for r in miss_word:
        w.writerow(["词条资源", ",".join(r["tags"]), r["path"], r["http"], "", r["kind"]])
    for r in tf_rows2:
        if not r["local_ok"] and str(r["http"]) in ("200", "206"):
            w.writerow([r["kind"], r["tag"], r["path"], r["http"], "", "源站有本地缺"])
    for r in ent_rows:
        if not r["local"] and str(r["http"]) in ("200", "206"):
            w.writerow([r["kind"] + "入口", r["tag"], r["path"], r["http"], "", "源站有本地缺"])

log(f"[{VOL}] 复核汇总 {json.dumps(res, ensure_ascii=False)[:1500]}")
log(f"[{VOL}] 完成")
