# -*- coding: utf-8 -*-
"""生成 缺口清单.csv（含「原因原文」列：URL + 状态码 + 返回体原文）"""
import json, csv, os
ROOT = r"D:\YxgsCapture\_zxbk"
ACK = json.load(open(os.path.join(ROOT, "gap_evidence.json"), encoding="utf-8"))

DEV = ("设备侧原文：adb devices -> 'HA2CQEY6\toffline' / 'HA2F1GC0\tdevice'；"
       "adb reconnect offline -> 'reconnecting HA2CQEY6' 后 devices 仅剩 HA2F1GC0；"
       "adb connect 127.0.0.1:5555 -> 'cannot connect to 127.0.0.1:5555: 由于目标计算机积极拒绝，无法连接。 (10061)'；"
       "adb mdns services -> 'List of discovered mdns services'（空）。"
       "本条目未发起任何 HTTP 请求：卡片为原生自绘、uiautomator 取不到文字，appId 只能点开页面从 WebView URL 拿，设备掉线即无法获得。")

EXTRA = {
 "G10": ("补充复核（play_list 路由命中测试）："
         "GET https://www.youxuegaoshou.com/nrmsui/resourceapl/student/play_list?resId=5948341294095367308&... -> 200 但返回 SPA 首页 HTML（<!DOCTYPE html><html lang=\"en\">…），非 JSON 接口；"
         "GET https://www.youxuegaoshou.com/gw/nrmsui/resourceapl/student/play_list?... -> 404 {\"error_msg\":\"404 Route Not Found\"}；"
         "GET https://api.youxuegaoshou.com/gw/rmsreses/play_list?resId=... （带 token / 不带 token）-> 均 404 {\"error_msg\":\"404 Route Not Found\"}；"
         "GET https://l1rss.czbanbantong.com/gw/rmsreses/play_list?resId=... -> 404 <!DOCTYPE HTML PUBLIC \"-//IETF//DTD HTML 2.0//EN\"> … <h1>Not Found</h1>"),
 "G11": ("补充复核：GET https://api.youxuegaoshou.com/gw/rmsreses/play_list?resId=5948341294095367308 / ?resId=5586016822212654757 -> 均 404 {\"error_msg\":\"404 Route Not Found\"}（带 token 与不带 token 相同）；"
         "GET https://www.youxuegaoshou.com/nrmsui/resourceapl/student/courseDetail?item={\"bookId\":\"5948341294095367308\"} -> 200 返回 SPA 首页 HTML（课程页壳，不含讲次数据）。"),
 "G12": ("补充复核：GET https://api.youxuegaoshou.com/gw/rmsreses/play_list?resId=9061567992371307321 -> 404 {\"error_msg\":\"404 Route Not Found\"}；"
         "find_by_id 200 返回体仅课程元数据（createName/updateName/updateTime…），无 itemDTOList 内容；叶子 itemDTOList 为 []（来自 get_subject_cats 200 返回体）。"),
 "G16": ("补充复核（错词本路由）：GET https://api.youxuegaoshou.com/gw/capp/api/eng/ai/s/qwrongbook/v1/wrongWord?type=27&limit=5&start=0 （带 token）-> 404 '404 page not found'；不带 token -> 401 {\"message\":\"Missing JWT token in request\",\"code\":401}；"
         "追加 &appCode=gzyy_zsy_1 -> 仍 404 '404 page not found'。"
         "注：早前记录该接口曾返回 200 {\"total\":0,\"list\":[],\"pageNum\":…,\"pages\":…}，本轮同一路径未能复现，判为路径/参数待重试，未据此断言题库为空。"),
 "G07": ("补充复核：GET https://l1rss.czbanbantong.com/h5_release_1/xxyy_dcsj_1/src/settings.js -> 200，308 B，内容为 window._CCSettings={platform:\"web-mobile\",groupList:[\"default\",\"share\"],collisionMatrix:[[false],[false,false]],hasResourcesBundle:true,hasStartSceneBundle:false,remoteBundles:[],subpackages:[],launchScene:\"db://assets/Scene/Loading.fire\"…} —— 全文**无 bundleVers 字段**，故无法得到 bundle 名单，loadDir 全量枚举不可行。"),
}

ROWS = []
def rawof(gid):
    rec = [r for r in ACK if r["gap_id"] == gid][0]
    parts = []
    seen = set()
    for p in rec["probes"]:
        k = (p["url"], p["status"])
        if k in seen: continue
        seen.add(k)
        parts.append("UA=%s GET %s -> %s | %s" % (p["ua"], p["url"], p["status"], (p["body_head"] or "")[:160]))
    if gid in EXTRA:
        parts.append(EXTRA[gid])
    return "  ‖  ".join(parts) if parts else ""

META = [
 ("G01", "拓展区·牛津自然拼读", "本轮没取", "本轮没取（不是取不到）", "appId、页面标题、讲次与内部构成", "真机首页拓展区卡片位（1200 宽图坐标 310×880）", DEV, "恢复 HA2CQEY6 后单卡点开，读 WebView URL 得 appId，再按 B/C 类流程取"),
 ("G02", "拓展区·典范英语阅读", "本轮没取", "本轮没取（不是取不到）", "同上", "真机拓展区（890×880）", DEV, "同上"),
 ("G03", "拓展区·新概念英语1", "本轮没取", "本轮没取（不是取不到）", "同上", "真机拓展区（310×1180）", DEV, "同上"),
 ("G04", "拓展区·新概念英语2", "本轮没取", "本轮没取（不是取不到）", "同上", "真机拓展区（890×1180）", DEV, "同上"),
 ("G05", "拓展区·英语视听", "本轮没取", "本轮没取（不是取不到）", "同上", "真机拓展区（310×1490）", DEV, "同上"),
 ("G06", "拓展区·英语晨读", "本轮没取", "本轮没取（不是取不到）", "同上", "真机拓展区（890×1490）", DEV, "同上"),
 ("G07", "AI单词速记（Cocos 壳 xxyy_dcsj_1）", "取不到", "源站没上线（构建无 bundleVers，web 侧不可枚举）",
  "bundle 名单 → 无法 loadDir 全量整包（仅能取壳 3 个内置 bundle）",
  "index.html / src/settings.js（5 主机 × 双 UA）", rawof("G07"), "改走真机：点开 AI单词速记 页，用 CDP Network 抓真实 bundle 请求名后按名 loadBundle"),
 ("G08", "AI单词速记 产品码目录 xxyy_zxdcsj_1", "取不到", "声明了但 404（该码无独立 H5 目录）",
  "独立 H5 目录（判断其是否为独立应用）", "index.html（5 主机 × 双 UA）", rawof("G08"), "无需再取：该码只作 appId/appCode 用，壳在 xxyy_dcsj_1"),
 ("G09", "小学产品码 xxyy_xsxsc8z_1", "取不到", "声明了但 404（仅作 appCode/参数表键）",
  "独立 H5 目录", "index.html（5 主机 × 双 UA）", rawof("G09"), "无需再取：score_raise.json 里它只是键，壳仍是 gzyy_zsy_1"),
 ("G10", "趣味语法课（小学语法）正片", "取不到", "付费墙挡住（结构在、正片未对该账号开放）",
  "单讲视频/互动课件", "play_list（4 种路径）× find_by_id × promoteInfo_by_id", rawof("G10"), "用已购账号或在真机点开单讲，看视频请求 URL（playUrl）后再取"),
 ("G11", "自然拼读 L1/L2 正片", "取不到", "付费墙挡住",
  "讲次视频/互动", "play_list × courseDetail × find_by_id", rawof("G11"), "同上"),
 ("G12", "核心考点通关 题目正片", "取不到", "付费墙挡住（题目由做题流程下发）",
  "87 考点对应题目", "play_list × find_by_id × get_subject_cats 叶子", rawof("G12"), "做题账号实做一遍，抓 scheme/paper 请求体"),
 ("G13", "自适应提分 history/result", "取不到", "源站没上线（服务端未部署）",
  "历史结果接口", "3 主机 × 双 UA × 带/不带 token", rawof("G13"), "无需再取：前端已调用但服务端 404，属未部署功能"),
 ("G14", "自适应提分 词条图片", "取不到", "路径未命中待重试（命名规律未解开）",
  "词条配图（imgName 对应文件）", "{id}.jpg / {word}.jpg 两种命名 × 双主机", rawof("G14"), "读 imgName 字段值直接拼；或真机 CDP 抓真实图片请求"),
 ("G15", "自适应提分 aporia_ability 表", "取不到", "源站没上线（表在、内容空）",
  "难点→能力参数", "rules/aporia_ability.json × 5 主机", rawof("G15"), "无需再取：内容就是空数组"),
 ("G16", "自适应提分 题库枚举", "取不到", "路径未命中待重试（题目服务端按轮下发）",
  "题库/学案全集", "scheme/data、wrongWord 多路径 × 带/不带 token", rawof("G16"), "做题流程内抓包取当轮 scheme；或申请内容侧协助"),
 ("G17", "非课程目录型节点（母壳 tbzzx_ht_1 / Cocos 应用 gzyy_zsy_1 / 频道页 8727789556765191791）", "取不到",
  "声明了但无目录（HTTP 200 但业务 code=500 catalogue is not exist）",
  "课程目录树（这三类节点本就不承载 catalogue）",
  "cat_subject_message?appId=（3 个 id 各一次，带 token）",
  "GET https://api.youxuegaoshou.com/gw/rescenterapi/nrms/rms/v1/catalogue/cat_subject_message?appId=tbzzx_ht_1 -> HTTP 200 | {\"code\":\"500\",\"message\":\"catalogue is not exist\",\"subCode\":\"500\",\"subMsg\":\"url=https://api.youxuegaoshou.com:9080/rms/v1/catalogue/cat_subject_message,message=catalogue is not exist\"}。"
  "同一返回体亦出现于 appId=gzyy_zsy_1 与 parentIds=8727789556765191791。"
  "对照：appId=xxyy_htchsj_1 -> HTTP 200 {\"code\":\"200\",\"message\":\"操作成功\"} 且 children=1。",
  "无需再取：搜索目录请用其 appId（如 xxyy_htchsj_1），壳 id 不承载 catalogue"),
]

OUT = os.path.join(ROOT, "缺口清单.csv")
with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, quoting=csv.QUOTE_ALL)
    w.writerow(["缺口ID", "板块", "类别", "判定（建议，最终由入库线定）", "缺什么", "试过哪些入口", "原因原文（URL + 状态码 + 返回体原文）", "下一步"])
    for r in META:
        w.writerow(list(r))
print("written", OUT, os.path.getsize(OUT), "bytes")
for r in META:
    print(r[0], r[2], r[3][:28], "raw_len", len(r[6]))
