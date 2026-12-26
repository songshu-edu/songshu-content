# -*- coding: utf-8 -*-
"""Vite/SPA H5 壳+分片全量取：从 index.html 起递归解析 js/css 引用
用法: python vite_get.py <appKey> [maxFiles]"""
import sys, os, re, json, time, requests
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor

UA = "Mozilla/5.0 (Linux; Android 11; Pixel 4) AppleWebKit/537.36 Chrome/95 Mobile Safari/537.36"
ROOT = r"D:\YxgsCapture\_zxbk"
RAWDIR = os.path.join(ROOT, "raw")
BASES = ["https://l1rss.czbanbantong.com/h5_release_1/{0}/",
         "https://www.youxuegaoshou.com/h5_release_1/{0}/"]
EXT = re.compile(r"\.(js|mjs|css|png|jpe?g|gif|svg|webp|mp3|mp4|m4a|json|woff2?|ttf|otf|atlas|plist|bin|txt|xml|ico|wasm)(\?|$)", re.I)
REF = re.compile(r"""["'`(]((?:\.{0,2}/|/h5_release_1/)[^"'`()\s\\]{2,300}?\.(?:js|mjs|css|png|jpe?g|gif|svg|webp|mp3|mp4|m4a|json|woff2?|ttf|otf|atlas|plist|bin|wasm))["'`)]""", re.I)
TEXT = ("javascript", "css", "html", "json", "plain", "xml")

key = sys.argv[1]
MAXF = int(sys.argv[2]) if len(sys.argv) > 2 else 4000
# 选一个可用 base
base = None
s = requests.Session(); s.headers.update({"User-Agent": UA})
for b in BASES:
    try:
        r = s.get(b.format(key) + "index.html", timeout=30)
        if r.status_code == 200 and len(r.content) > 200:
            base = b.format(key); break
    except Exception:
        pass
if not base:
    print(key, "无入口"); sys.exit(1)
prefix = urlparse(base).netloc + urlparse(base).path
out = os.path.join(RAWDIR, key)
seen, queue, files = set(), [base + "index.html"], []
def local(u):
    p = urlparse(u)
    return os.path.join(out, p.path.lstrip("/"))
def fetch(u):
    fp = local(u)
    if os.path.exists(fp) and os.path.getsize(fp) > 0:
        return u, 200, open(fp, "rb").read(), "skip"
    for a in range(3):
        try:
            r = s.get(u, timeout=60)
            if r.status_code == 200:
                os.makedirs(os.path.dirname(fp), exist_ok=True)
                open(fp, "wb").write(r.content)
                return u, 200, r.content, "ok"
            if r.status_code in (403, 429):
                return u, r.status_code, b"", "throttle"
            return u, r.status_code, b"", "miss"
        except Exception:
            time.sleep(1 + a)
    return u, -1, b"", "err"

while queue and len(seen) < MAXF:
    batch, queue = queue[:12], queue[12:]
    with ThreadPoolExecutor(max_workers=8) as ex:
        for u, st, body, tag in ex.map(fetch, batch):
            seen.add(u)
            ct = u.rsplit(".", 1)[-1].lower()
            if st != 200:
                continue
            if ct in ("js", "mjs", "css", "html", "json") or tag == "skip":
                try:
                    txt = body.decode("utf-8", "ignore")
                except Exception:
                    continue
                if ct == "html":
                    for m in re.finditer(r'(?:src|href)="([^"]+)"', txt):
                        cand = urljoin(u, m.group(1))
                        if prefix in cand and cand not in seen and EXT.search(cand):
                            queue.append(cand)
                for m in REF.finditer(txt):
                    cand = urljoin(u, m.group(1))
                    if prefix not in cand or cand in seen or not EXT.search(cand):
                        continue
                    queue.append(cand)
    print(key, "fetched", len(seen), "queued", len(queue), flush=True)

n = sum(len(f) for _, _, f in os.walk(out))
sz = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(out) for f in fs)
json.dump({"app": key, "base": base, "files": n, "bytes": sz},
          open(os.path.join(ROOT, "lists", f"{key}_vite.json"), "w"), indent=1)
print(f"{key}: DONE files={n} bytes={sz} ({sz/1048576:.2f}MB)")
