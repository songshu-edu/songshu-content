# -*- coding: utf-8 -*-
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cocos_get

BASE = "https://l1rss.czbanbantong.com/h5_release_1/{0}/"
APPS = [
    "xxyy_pindu3_1",
    "xxyy_yinbiao_1",
    "xxyy_xscgfcsg_1",
    "xxyy_zxdcsj_1",
    "xxyy_dcsj_1",
    "gzyy_zsy_1",
]
only = sys.argv[1:] if len(sys.argv) > 1 else None
for a in APPS:
    if only and a not in only:
        continue
    lst = os.path.join(cocos_get.LISTDIR, f"{a}_urls.json")
    try:
        if not os.path.exists(lst):
            t0 = time.time()
            cocos_get.enum_app(a, BASE.format(a))
            print("  enum %.0fs" % (time.time() - t0), flush=True)
        cocos_get.dl_app(a, 10)
    except Exception as e:
        print(a, "EXC", repr(e)[:300], flush=True)
