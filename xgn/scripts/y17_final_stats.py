# -*- coding: utf-8 -*-
"""收尾：旧版两册缺口清单 + 各册最新统计"""
import os, sys, json, csv, hashlib
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = r"D:\YxgsCapture\新概念"
VD = os.path.join(ROOT, "_复核")

# ---- 旧版二册缺口清单 ----
p2 = os.path.join(ROOT, "新概念二旧版-5583522030329200728", "缺口清单.csv")
with open(p2, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["类别", "课序号", "课id", "课文/资源id", "本地目标", "源站路径", "实测", "结论", "说明"])
    w.writerow(["视频", "001", "", "5583522030329200735", "", "promoteInfo_by_id?id=5583522030329200735",
                "code=200 但 promoteVideo 为空；同课其余 4 个模块(1.1/1.2/1.3/1.4)均有 rcode；连测 5 次结果一致",
                "源站无视频", "第1课 1.5 文化点滴 平台未上传视频，非抓取遗漏"])
p3 = os.path.join(ROOT, "新概念三旧版-5948345932660022377", "缺口清单.csv")
with open(p3, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["类别", "课序号", "课id", "课文/资源id", "本地目标", "源站路径", "实测", "结论", "说明"])
    w.writerow(["—", "", "", "", "", "", "60 课 60 模块 play_list 全部 OK，120 条 URL 全部 206", "无缺口", "仅登记清单，未下载视频本体"])

# ---- H5 两册缺口清单补记 ----
NOTE1 = ("教材例句(tag 目录路径)404 共 2546 条：三镜像 x 双UA 抽样 40 条全部 404，但每个词的音频都已从其他课目录取得"
         "（3570 条引用 = 1024 条本课文件 + 2546 条同词副本，0 条全无），详见 _复核\\jclj_核对.csv")
p = os.path.join(ROOT, "新概念一-8537768624358096996", "缺口清单.csv")
rows = list(csv.reader(open(p, encoding="utf-8-sig")))
rows.append(["复核说明", "", "", "", "", "", "见 _复核\\jclj_核对.csv", "", NOTE1, "", "", "", "", "内容无缺口", ""])
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    csv.writer(f).writerows(rows)

# ---- 统计 ----
stats = {}
for d in sorted(os.listdir(ROOT)):
    pp = os.path.join(ROOT, d)
    if not os.path.isdir(pp):
        continue
    n = b = 0
    per = {}
    for dp, dn, fn in os.walk(pp):
        for f in fn:
            fp = os.path.join(dp, f)
            try:
                sz = os.path.getsize(fp)
            except OSError:
                continue
            n += 1; b += sz
            top = os.path.relpath(dp, pp).split(os.sep)[0]
            t = per.setdefault(top, [0, 0]); t[0] += 1; t[1] += sz
    stats[d] = {"files": n, "bytes": b, "MB": round(b / 1048576, 1),
                "top": {k: {"files": v[0], "MB": round(v[1] / 1048576, 1)} for k, v in sorted(per.items())}}
tot = sum(v["files"] for v in stats.values()); totb = sum(v["bytes"] for v in stats.values())
stats["_合计"] = {"files": tot, "bytes": totb, "MB": round(totb / 1048576, 1)}
json.dump(stats, open(os.path.join(VD, "stats_after.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: {"files": v.get("files"), "MB": v.get("MB")} for k, v in stats.items()}, ensure_ascii=False, indent=1))
