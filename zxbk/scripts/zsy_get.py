# -*- coding: utf-8 -*-
"""AI 自适应提分算法资产取数：7 张参数表 + 词库三档 + 词发音 mp3 + 主逻辑 JS"""
import os, io, json, hashlib, time, sys, requests
from concurrent.futures import ThreadPoolExecutor
UA = "Mozilla/5.0 (Linux; Android 11; Pixel 4) AppleWebKit/537.36 Chrome/95 Mobile Safari/537.36"
ROOT = r"D:\YxgsCapture\_zxbk"
Z = os.path.join(ROOT, "zsy")
BLKZ = r"D:\YxgsCapture\_blk\zsy"
os.makedirs(os.path.join(Z, "rules"), exist_ok=True)
os.makedirs(os.path.join(Z, "words"), exist_ok=True)
os.makedirs(os.path.join(Z, "audio"), exist_ok=True)
s = requests.Session(); s.headers.update({"User-Agent": UA})

def get(u, hdr=None):
    try:
        r = s.get(u, timeout=60, headers=hdr or {})
        return r.status_code, r.content
    except Exception as e:
        return -1, str(e).encode()

NAMES = ["score_raise", "copywriting", "period_ability", "aporia_ability",
         "grade_ability", "target_rule", "search_rule"]
HOSTS = ["https://l1rss.czbanbantong.com", "https://www.youxuegaoshou.com"]
SUBS = ["/h5_res_1/xkcp_common/gzyy_zsy_1/app/", "/h5_res_1/xkcp_common/gzyy_zsy_1/rules/"]

report = []
for n in NAMES:
    hit = None
    for h in HOSTS:
        for sub in SUBS:
            u = h + sub + n + ".json"
            st, c = get(u)
            if st == 200 and c[:1] in (b"{", b"["):
                open(os.path.join(Z, "rules", n + ".json"), "wb").write(c)
                hit = (u, len(c), st); break
        if hit: break
    if hit:
        report.append((n, hit[0].split("/h5_res_1")[1], hit[1], 200))
        print("OK", n, hit[1])
    else:
        report.append((n, "-", 0, st))
        print("MISS", n, st)
json.dump(report, open(os.path.join(Z, "rules", "_fetch_report.json"), "w"), ensure_ascii=False, indent=1)

# 词库三档：优先用已落盘快照，缺失则重取
tok = open(r"D:\YxgsCapture\_zxbk\scripts\token_student.txt").read().strip()
H = {"Authorization": "Bearer " + tok, "tenantId": "1", "clienttype": "student"}
API = "https://api.youxuegaoshou.com/gw/capp/api/eng/ai/v2"
for stage in ["0001", "0002", "0003"]:
    src = os.path.join(BLKZ, f"words_stage{stage}.json")
    dst = os.path.join(Z, "words", f"stage{stage}.json")
    if os.path.exists(src):
        open(dst, "wb").write(open(src, "rb").read())
        print("word bank copied", stage, os.path.getsize(dst))
    else:
        st, c = get(f"{API}/test/word/info?appCode=gzyy_zsy_1&stage={stage}", H)
        print("word bank fetch", stage, st, len(c))
        if st == 200:
            open(dst, "wb").write(c)

# 主逻辑 JS
for fn in os.listdir(BLKZ):
    if fn.endswith(".js") and os.path.getsize(os.path.join(BLKZ, fn)) > 50000:
        open(os.path.join(Z, fn), "wb").write(open(os.path.join(BLKZ, fn), "rb").read())
        print("main js copied", fn, os.path.getsize(os.path.join(Z, fn)))

# 词发音
ids = []
for stage in ["0001", "0002", "0003"]:
    p = os.path.join(Z, "words", f"stage{stage}.json")
    if not os.path.exists(p): continue
    d = json.load(open(p, encoding="utf-8"))
    arr = d.get("data") or d.get("list") or (d if isinstance(d, list) else [])
    if isinstance(arr, dict):
        arr = arr.get("list") or arr.get("records") or []
    for w in arr:
        if isinstance(w, dict) and w.get("word") and w.get("id") is not None:
            ids.append((w["id"], w["word"]))
print("words total", len(ids), "uniq", len(set(ids)))
def one(t):
    wid, word = t
    fp = os.path.join(Z, "audio", f"{wid}.mp3")
    if os.path.exists(fp) and os.path.getsize(fp) > 0:
        return "skip"
    h = hashlib.md5(word.encode("utf-8")).hexdigest()
    u = f"https://l1rss.czbanbantong.com/h5_res_1/gzyy_zsy_1/res/{int(wid)%300}/{wid}/{h}.mp3"
    st, c = get(u)
    if st == 200 and len(c) > 500:
        open(fp, "wb").write(c); return "ok"
    return f"miss{st}"
res = {}
with ThreadPoolExecutor(max_workers=10) as ex:
    for r in ex.map(one, sorted(set(ids))):
        res[r] = res.get(r, 0) + 1
print("audio:", res)
