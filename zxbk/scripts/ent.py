# -*- coding: utf-8 -*-
"""取单个 Cocos 应用入口壳（index.html / settings.js / config.js / static/config.js）到 _blk
用法: python ent.py <appKey> [...]"""
import sys, os, re, requests
UA = "Mozilla/5.0 (Linux; Android 11; Pixel 4) AppleWebKit/537.36 Chrome/95 Mobile Safari/537.36"
BLK = r"D:\YxgsCapture\_blk"
BASES = ["https://l1rss.czbanbantong.com/h5_release_1/{0}/",
         "https://www.youxuegaoshou.com/h5_release_1/{0}/"]
s = requests.Session(); s.headers.update({"User-Agent": UA})

def get(u):
    try:
        r = s.get(u, timeout=30)
        return r.status_code, r.content
    except Exception as e:
        return -1, str(e).encode()

for key in sys.argv[1:]:
    d = os.path.join(BLK, key); os.makedirs(d, exist_ok=True)
    html = None
    for b in BASES:
        st, c = get(b.format(key) + "index.html")
        if st == 200 and b"GameCanvas" in c or (st == 200 and b"<html" in c):
            html = c.decode("utf-8", "ignore"); base = b.format(key); break
    if html is None:
        st, c = get(BASES[0].format(key) + "index.html")
        print(key, "index.html", st, len(c)); continue
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html)
    srcs = re.findall(r'src="([^"]+)"', html)
    got = []
    for src in srcs:
        if src.startswith("//") or src.startswith("http"):
            continue
        st, c = get(base + src)
        if st == 200 and len(c) < 3_000_000:
            fp = os.path.join(d, os.path.basename(src))
            open(fp, "wb").write(c)
            got.append((os.path.basename(src), len(c)))
    print(key, "OK", got[:6])
