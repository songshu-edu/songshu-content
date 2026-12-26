# -*- coding: utf-8 -*-
"""Cocos 2.x 整包取数：CDP 驱动页面 loadDir 全量加载 -> performance 资源清单 -> 落盘 JSON -> 下载
用法:
  python cocos_get.py enum <appKey> <baseUrl> [settingsJsPath]
  python cocos_get.py dl   <appKey> [workers]
"""
import subprocess, time, json, urllib.request, urllib.parse, os, sys, re, collections
from websocket import create_connection
import requests

CH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
ROOT = r"D:\YxgsCapture\_zxbk"
LISTDIR = os.path.join(ROOT, "lists")
RAWDIR = os.path.join(ROOT, "raw")
BLK = r"D:\YxgsCapture\_blk"
UA = "Mozilla/5.0 (Linux; Android 11; Pixel 4) AppleWebKit/537.36 Chrome/95 Mobile Safari/537.36"

def bundle_names(key):
    txt = ""
    p = os.path.join(BLK, key, "settings.js")
    if os.path.exists(p):
        txt = open(p, encoding="utf-8", errors="ignore").read()
    else:
        q = os.path.join(BLK, key, "index.html")
        if not os.path.exists(q):
            return None
        txt = open(q, encoding="utf-8", errors="ignore").read()
    m = re.search(r"bundleVers:\s*\{", txt)
    if not m:
        return []
    i = m.end(); depth = 1
    while i < len(txt) and depth:
        if txt[i] == "{": depth += 1
        elif txt[i] == "}": depth -= 1
        i += 1
    body = txt[m.end():i - 1]
    return re.findall(r'([A-Za-z0-9_\-]+)\s*:\s*"', body)

JS = r"""
(async () => {
  performance.setResourceTimingBufferSize(60000);
  var names = __NAMES__;
  var log = [];
  for (var i = 0; i < names.length; i++) {
    var n = names[i], b = null;
    try { b = cc.assetManager.bundles.get(n); } catch (e) {}
    if (!b) {
      await new Promise(function (r) { cc.assetManager.loadBundle(n, function (e, bb) { b = bb; r(); }); });
    }
    if (!b) { log.push(n + ':LOADFAIL'); continue; }
    var cnt = -1;
    await new Promise(function (r) { b.loadDir('', null, null, function (e, a) { cnt = (a && a.length) || 0; r(); }); });
    log.push(n + ':' + cnt);
  }
  var all = performance.getEntriesByType('resource').map(function (e) { return e.name; });
  return JSON.stringify({ log: log, urls: all });
})()
"""

def enum_app(key, url, port=9421):
    names = bundle_names(key)
    if names is None:
        print(key, "缺 settings.js"); return
    ud = rf"D:\YxgsCapture\_tmp\cdp_{key}"
    os.makedirs(ud, exist_ok=True)
    proc = subprocess.Popen([CH, "--headless=new", f"--remote-debugging-port={port}", f"--user-data-dir={ud}",
                             "--no-first-run", "--disable-gpu", "--window-size=900,1600", "--mute-audio",
                             f"--user-agent={UA}", "about:blank"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=2).read(); break
            except Exception:
                time.sleep(0.5)
        req = urllib.request.Request(f"http://127.0.0.1:{port}/json/new?{urllib.parse.quote(url, safe='')}", method="PUT")
        tab = json.loads(urllib.request.urlopen(req, timeout=10).read())
        ws = create_connection(tab["webSocketDebuggerUrl"], timeout=900, suppress_origin=True)
        i = 0
        def cmd(m, pp=None):
            nonlocal i
            i += 1
            ws.send(json.dumps({"id": i, "method": m, "params": pp or {}}))
            while True:
                msg = json.loads(ws.recv())
                if msg.get("id") == i: return msg
        cmd("Runtime.enable")
        ok = False
        for _ in range(60):
            r = cmd("Runtime.evaluate", {"expression": "typeof cc!=='undefined' && !!cc.assetManager", "returnByValue": True})
            if r.get("result", {}).get("result", {}).get("value"):
                ok = True; break
            time.sleep(1)
        if not ok:
            print(key, "引擎未起"); return
        js = JS.replace("__NAMES__", json.dumps(names))
        r = cmd("Runtime.evaluate", {"expression": js, "awaitPromise": True, "returnByValue": True, "timeout": 1800000})
        v = r.get("result", {}).get("result", {}).get("value")
        if not v:
            print(key, "eval 失败:", json.dumps(r)[:800]); return
        d = json.loads(v)
        pre = f"/h5_release_1/{key}/assets/"
        urls = sorted(set(u for u in d["urls"] if pre in u))
        other = sorted(set(u for u in d["urls"] if pre not in u and ("/h5_release_1/" in u or "/h5_res_1/" in u)))
        os.makedirs(LISTDIR, exist_ok=True)
        json.dump({"app": key, "page": url, "bundles_declared": names, "load_log": d["log"],
                   "count": len(urls), "other_assets": other, "urls": urls},
                  open(os.path.join(LISTDIR, f"{key}_urls.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        c = collections.Counter(os.path.splitext(urllib.parse.urlparse(u).path)[1].lower() for u in urls)
        print(f"{key}: bundles={names} log={d['log']}")
        print(f"  asset_urls={len(urls)} ext={dict(c.most_common(10))} other={len(other)}")
        ws.close()
    finally:
        proc.kill()

def dl_app(key, workers=8):
    from concurrent.futures import ThreadPoolExecutor
    lst = json.load(open(os.path.join(LISTDIR, f"{key}_urls.json"), encoding="utf-8"))
    urls = lst["urls"]
    base = os.path.join(RAWDIR, key)
    def one(u):
        p = urllib.parse.urlparse(u)
        fp = os.path.join(base, p.path.lstrip("/"))
        if os.path.exists(fp) and os.path.getsize(fp) > 0:
            return ("skip", os.path.getsize(fp))
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        for attempt in range(3):
            try:
                r = requests.get(u, timeout=90, headers={"User-Agent": UA})
                if r.status_code == 200:
                    tmp = fp + ".part"
                    open(tmp, "wb").write(r.content)
                    os.replace(tmp, fp)
                    return ("ok", len(r.content))
                if r.status_code in (403, 429):
                    return ("throttle", r.status_code)
            except Exception:
                time.sleep(1 + attempt)
        return ("fail: " + u[-60:], -1)
    ok = skip = 0; fails = []; tot = 0; thr = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for st, n in ex.map(one, urls):
            if st == "ok": ok += 1; tot += n
            elif st == "skip": skip += 1; tot += n
            elif st == "throttle": thr += 1
            else: fails.append(st)
    print(f"{key}: ok={ok} skip={skip} fail={len(fails)} throttle={thr} bytes={tot} ({tot/1048576:.2f}MB)")
    for f in fails[:8]: print("   FAIL", f)

if __name__ == "__main__":
    if sys.argv[1] == "enum":
        enum_app(sys.argv[2], sys.argv[3])
    else:
        dl_app(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 8)
