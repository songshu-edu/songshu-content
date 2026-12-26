# -*- coding: utf-8 -*-
"""开页 + 执行任意 JS + 记录网络：python probe.py <url> <jsfile> [waitsec]"""
import subprocess, time, json, urllib.request, urllib.parse, os, sys
from websocket import create_connection
CH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

def main():
    url, jsf = sys.argv[1], sys.argv[2]
    wait = float(sys.argv[3]) if len(sys.argv) > 3 else 12
    port = 9411
    ud = r"D:\YxgsCapture\_tmp\probe"
    p = subprocess.Popen([CH, "--headless=new", f"--remote-debugging-port={port}", f"--user-data-dir={ud}",
                          "--no-first-run", "--disable-gpu", "--window-size=900,1600", "--mute-audio",
                          "--user-agent=Mozilla/5.0 (Linux; Android 11; Pixel 4) AppleWebKit/537.36 Chrome/95 Mobile Safari/537.36",
                          "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(40):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=2).read(); break
            except Exception:
                time.sleep(0.5)
        req = urllib.request.Request(f"http://127.0.0.1:{port}/json/new?{urllib.parse.quote(url, safe='')}", method="PUT")
        tab = json.loads(urllib.request.urlopen(req, timeout=10).read())
        ws = create_connection(tab["webSocketDebuggerUrl"], timeout=300, suppress_origin=True)
        i = 0
        def cmd(m, pp=None):
            nonlocal i
            i += 1
            ws.send(json.dumps({"id": i, "method": m, "params": pp or {}}))
            while True:
                msg = json.loads(ws.recv())
                if msg.get("id") == i: return msg
        cmd("Runtime.enable")
        time.sleep(wait)
        js = open(jsf, encoding="utf-8").read()
        r = cmd("Runtime.evaluate", {"expression": js, "awaitPromise": True, "returnByValue": True, "timeout": 600000})
        val = r.get("result", {}).get("result", {}).get("value")
        outp = os.path.join(r"D:\YxgsCapture\_zxbk\lists", "probe_last.json")
        if val is not None:
            open(outp, "w", encoding="utf-8").write(val)
            print("SAVED", outp, "len", len(val))
        else:
            print("EVAL FAIL", json.dumps(r, ensure_ascii=False)[:600])
        ws.close()
    finally:
        p.kill()

main()
