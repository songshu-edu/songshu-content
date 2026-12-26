# -*- coding: utf-8 -*-
"""完整性复核：资源点对账 + Range 206 抽检 + 文件字节对账"""
import os, json, glob, random, re, sys
import requests
ROOT = r"D:\YxgsCapture\_zxbk"
UA = "Mozilla/5.0 (Linux; Android 11) AppleWebKit/537.36 Chrome/95 Mobile Safari/537.36"
s = requests.Session(); s.headers.update({"User-Agent": UA})
COCOS = ["xxyy_pindu3_1", "xxyy_yinbiao_1", "xxyy_xscgfcsg_1", "gzyy_zsy_1"]
out = {}
for app in COCOS:
    lp = os.path.join(ROOT, "lists", f"{app}_urls.json")
    if not os.path.exists(lp):
        out[app] = {"status": "no list"}; continue
    lst = json.load(open(lp, encoding="utf-8"))
    urls = lst["urls"]
    base = os.path.join(ROOT, "raw", app)
    from urllib.parse import urlparse
    missing, sizes = [], 0
    for u in urls:
        fp = os.path.join(base, urlparse(u).path.lstrip("/"))
        if not os.path.exists(fp):
            missing.append(u)
        else:
            sizes += os.path.getsize(fp)
    # config 对账
    cfg_paths = 0; cfg_files = 0; bundles = 0
    for cf in glob.glob(os.path.join(base, "**", "config.*.json"), recursive=True):
        try:
            d = json.load(open(cf, encoding="utf-8"))
        except Exception:
            continue
        if "paths" not in d: continue
        bundles += 1
        cfg_paths += len(d.get("paths") or {})
        cfg_files += len(d.get("uuids") or [])
    # Range 抽检
    random.seed(7)
    samp = random.sample(urls, min(25, len(urls)))
    ok206 = 0; bad = []
    for u in samp:
        try:
            r = s.get(u, headers={"Range": "bytes=0-1023"}, timeout=30)
            if r.status_code == 206: ok206 += 1
            else: bad.append((u[-50:], r.status_code))
        except Exception as e:
            bad.append((u[-50:], "EXC"))
    out[app] = {"listed_urls": len(urls), "on_disk_missing": len(missing), "bytes_on_disk": sizes,
                "bundles_with_config": bundles, "config_paths_total": cfg_paths, "config_uuids_total": cfg_files,
                "load_log": lst.get("load_log"), "range_samples": len(samp), "range_206": ok206, "range_bad": bad[:5]}
    print(app, out[app]["listed_urls"], "files, missing", len(missing), "cfg_paths", cfg_paths, "uuids", cfg_files, "206", ok206, "/", len(samp))
json.dump(out, open(os.path.join(ROOT, "verify_cocos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
