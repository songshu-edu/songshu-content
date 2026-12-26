# -*- coding: utf-8 -*-
"""缺口证据采集：三镜像 × 双 UA，逐条记录 URL / 状态码 / 返回体原文"""
import json, os, requests, itertools
ROOT = r"D:\YxgsCapture\_zxbk"
OUT = os.path.join(ROOT, "gap_evidence.json")
UA1 = "Mozilla/5.0 (Linux; Android 11; Pixel 4) AppleWebKit/537.36 Chrome/95 Mobile Safari/537.36"
UA2 = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
HOSTS = ["https://l1rss.czbanbantong.com", "https://ncp.czbanbantong.com",
         "https://vfs.czbanbantong.com", "https://public.czbanbantong.com",
         "https://www.youxuegaoshou.com"]
tok = open(os.path.join(ROOT, "scripts", "token_student.txt")).read().strip()
APIH = {"Authorization": "Bearer " + tok, "tenantId": "1", "clienttype": "student"}
API = "https://api.youxuegaoshou.com"

def grab(u, extra=None):
    out = []
    for ua in (UA1, UA2):
        h = {"User-Agent": ua}
        if extra: h.update(extra)
        try:
            r = requests.get(u, headers=h, timeout=30, allow_redirects=True)
            body = r.content[:400]
            try:
                txt = body.decode("utf-8", "ignore")
            except Exception:
                txt = repr(body)
            out.append({"ua": "mobile" if ua is UA1 else "desktop", "url": u, "status": r.status_code,
                        "bytes": len(r.content), "ctype": r.headers.get("content-type", ""),
                        "body_head": txt.replace("\n", " ")[:260]})
        except Exception as e:
            out.append({"ua": "mobile" if ua is UA1 else "desktop", "url": u, "status": -1,
                        "bytes": 0, "ctype": "", "body_head": "EXC " + repr(e)[:120]})
    return out

ITEMS = [
    ("G01", "拓展区·牛津自然拼读", "本轮没取（设备掉线）", []),
    ("G02", "拓展区·典范英语阅读", "本轮没取（设备掉线）", []),
    ("G03", "拓展区·新概念英语1", "本轮没取（设备掉线）", []),
    ("G04", "拓展区·新概念英语2", "本轮没取（设备掉线）", []),
    ("G05", "拓展区·英语视听", "本轮没取（设备掉线）", []),
    ("G06", "拓展区·英语晨读", "本轮没取（设备掉线）", []),
    ("G07", "AI单词速记 settings.js", "源站没上线（jsb 分支专用，web 无此文件）",
     [(h + "/h5_release_1/xxyy_dcsj_1/src/settings.js", None) for h in HOSTS] +
     [(h + "/h5_release_1/xxyy_dcsj_1/index.html", None) for h in HOSTS]),
    ("G08", "AI单词速记 产品码目录 xxyy_zxdcsj_1", "源站没上线（非独立 H5 目录）",
     [(h + "/h5_release_1/xxyy_zxdcsj_1/index.html", None) for h in HOSTS]),
    ("G09", "小学产品码 xxyy_xsxsc8z_1 目录", "源站没上线（仅作 appCode/参数表键）",
     [(h + "/h5_release_1/xxyy_xsxsc8z_1/index.html", None) for h in HOSTS]),
    ("G10", "趣味语法课(小学语法) 正片 play_list", "拿不到（需授权账号/付费墙）",
     [(API + "/gw/rmsreses/play_list?resId=6539940740965296749&ct=1&filterType=0&teachFlag=0&detailPreviewType=0", APIH),
      (API + "/gw/rescenterapi/nrms/rms/v1/catalogue/promoteInfo_by_id?id=6539940740965296749", APIH),
      (API + "/gw/rescenterapi/nrms/rms/v1/catalogue/find_by_id?id=6539940740965296749", APIH)]),
    ("G11", "自然拼读 L1/L2 正片", "拿不到（需授权账号/付费墙）",
     [(API + "/gw/rmsreses/play_list?resId=5948341294095367308&ct=1&filterType=0&teachFlag=0&detailPreviewType=0", APIH),
      (API + "/gw/rmsreses/play_list?resId=5586016822212654757&ct=1&filterType=0&teachFlag=0&detailPreviewType=0", APIH),
      (API + "/gw/rescenterapi/nrms/rms/v1/catalogue/find_by_id?id=5948341294095367308", APIH)]),
    ("G12", "考点通关 题目正片", "拿不到（题目由做题流程下发）",
     [(API + "/gw/rmsreses/play_list?resId=9061567992371307321&ct=1&filterType=0&teachFlag=0&detailPreviewType=0", APIH),
      (API + "/gw/rescenterapi/nrms/rms/v1/catalogue/find_by_id?id=9061567992371307321", APIH)]),
    ("G13", "自适应提分 history/result", "源站没上线（服务端未部署）",
     [(h + "/gw/capp/api/eng/ai/v2/history/result?appCode=gzyy_zsy_1", APIH) for h in HOSTS[:1]] +
     [(API + "/gw/capp/api/eng/ai/v2/history/result?appCode=gzyy_zsy_1", APIH),
      (API + "/gw/capp/api/eng/ai/v2/history/result?appCode=gzyy_zsy_1", None)]),
    ("G14", "自适应提分 词条图片 {id}.jpg", "拿不到（命名规律未解开）",
     [("https://l1rss.czbanbantong.com/h5_res_1/gzyy_zsy_1/res/39/39/39.jpg", None),
      ("https://l1rss.czbanbantong.com/h5_res_1/gzyy_zsy_1/res/39/39/if.jpg", None),
      ("https://www.youxuegaoshou.com/h5_res_1/gzyy_zsy_1/res/39/39/39.jpg", None)]),
    ("G15", "自适应提分 aporia_ability 空表", "源站没上线（表在内容空）",
     [(h + "/h5_res_1/xkcp_common/gzyy_zsy_1/rules/aporia_ability.json", None) for h in HOSTS[:1]],
     ),
    ("G16", "自适应提分 题库枚举", "拿不到（题目服务端下发）",
     [(API + "/gw/capp/api/eng/ai/v2/scheme/data?appCode=gzyy_zsy_1&turn=1", APIH),
      (API + "/gw/capp/api/eng/ai/s/qwrongbook/v1/wrongWord?type=27&limit=5&start=0&appCode=gzyy_zsy_1", APIH)]),
]

allout = []
for it in ITEMS:
    gid, name, verdict = it[0], it[1], it[2]
    urls = it[3] if len(it) > 3 else []
    rec = {"gap_id": gid, "area": name, "verdict": verdict, "probes": []}
    for u, extra in urls:
        rec["probes"] += grab(u, extra)
    allout.append(rec)
    st = sorted(set((p["ua"], p["status"]) for p in rec["probes"]))
    print(gid, name, "probes", len(rec["probes"]), st)
json.dump(allout, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", OUT)
