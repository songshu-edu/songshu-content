# -*- coding: utf-8 -*-
"""B 类：接口目录逐层拉 + tqmsui 资源目录取
用法: python b_pull.py"""
import os, json, time, requests
ROOT = r"D:\YxgsCapture\_zxbk"
API = os.path.join(ROOT, "api")
UA = "Mozilla/5.0 (Linux; Android 11; Pixel 4) AppleWebKit/537.36 Chrome/95 Mobile Safari/537.36"
tok = open(r"D:\YxgsCapture\_zxbk\scripts\token_student.txt").read().strip()
H = {"Authorization": "Bearer " + tok, "tenantId": "1", "clienttype": "student", "User-Agent": UA}
B = "https://api.youxuegaoshou.com/gw/rescenterapi/nrms/rms/v1/catalogue"
s = requests.Session(); s.headers.update(H)

APPS = ["xxyy_htchsj_1", "tbzzx_ht_1", "xxyy_dcsjmsdx_1", "xxyy_mfzwl1_1",
        "xxyy_kdtg_jcbh", "xxyy_kdtg_zdgf", "xxyy_kdtg_yztz",
        "czyy_7yfkdtg_1", "czyy_8yfkdtg_1", "czyy_9yfkdtg_1", "czyy_txgxtg_1",
        "xxyy_xsctfk_jczs_1", "xxyy_xsctfk_xscyf_1", "xxyy_xsctfk_ydxz_1",
        "xxyy_pindu3_1", "xxyy_yinbiao_1", "xxyy_xscgfcsg_1", "gzyy_zsy_1",
        "8727789556765191791"]

def j(u, **kw):
    try:
        r = s.get(u, timeout=45, **kw)
        if r.headers.get("content-type", "").find("json") > -1:
            return r.status_code, r.json(), len(r.content)
        return r.status_code, None, len(r.content)
    except Exception as e:
        return -1, None, 0

summary = []
for app in APPS:
    d = os.path.join(API, app); os.makedirs(d, exist_ok=True)
    rec = {"app": app}
    st, body, n = j(f"{B}/cat_subject_message?appId={app}")
    rec["cat_subject_message"] = st
    if st == 200 and body:
        json.dump(body, open(os.path.join(d, "cat_subject_message.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    kids, page, total, pages = [], 1, 0, 1
    while page <= pages and page <= 20:
        st, body, n = j(f"{B}/list_catalogue_by_parent?parentIds={app}&pageNum={page}&pageSize=100")
        if st != 200 or not body: break
        data = body.get("data") or {}
        c = data.get("content") or []
        kids += c
        total = data.get("total") or len(kids)
        pages = data.get("pages") or 1
        page += 1
    json.dump(kids, open(os.path.join(d, "children.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    rec.update({"children_total": total, "children_got": len(kids)})
    books = [k.get("id") for k in kids if k.get("id")][:60]
    got = 0
    os.makedirs(os.path.join(d, "cats"), exist_ok=True)
    for bid in books:
        st, body, n = j(f"{B}/get_subject_cats?bookId={bid}")
        if st == 200 and body:
            json.dump(body, open(os.path.join(d, "cats", f"{bid}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            got += 1
    rec["books_desc"] = len(books); rec["books_cats_ok"] = got
    summary.append(rec)
    print(rec, flush=True)
    time.sleep(0.3)

json.dump(summary, open(os.path.join(API, "_summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# tqmsui 资源目录
MR = os.path.join(ROOT, "raw", "tqmsui")
for a in ["xxyy_kdtg_jcbh", "xxyy_kdtg_zdgf", "xxyy_kdtg_yztz"]:
    for host in ["https://l1rss.czbanbantong.com", "https://www.youxuegaoshou.com"]:
        try:
            r = s.get(f"{host}/h5_res_1/xkcp_common/xcgyy_yftfgl/{a}/rule.json", timeout=20)
            if r.status_code == 200:
                dd = os.path.join(MR, a); os.makedirs(dd, exist_ok=True)
                open(os.path.join(dd, "rule.json"), "wb").write(r.content)
                imgs = json.loads(r.text).get("imgs", "").split("|")
                ok = 0
                for im in imgs:
                    if not im: continue
                    rr = s.get(f"{host}/h5_res_1/xkcp_common/xcgyy_yftfgl/{a}/imgs/{im}", timeout=30)
                    if rr.status_code == 200:
                        open(os.path.join(dd, im), "wb").write(rr.content); ok += 1
                print("tqmsui", a, host.split("//")[1], "imgs", ok, "/", len(imgs))
                break
        except Exception as e:
            print("tqmsui", a, host, repr(e)[:120])
