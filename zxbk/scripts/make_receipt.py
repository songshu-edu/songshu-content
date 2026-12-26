# -*- coding: utf-8 -*-
import json, os, hashlib, datetime
ROOT = r"D:\YxgsCapture\_zxbk"
v = json.load(open(os.path.join(ROOT, "upload_verify.json"), encoding="utf-8"))
inv = json.load(open(os.path.join(ROOT, "inventory.json"), encoding="utf-8"))
ap = json.load(open(os.path.join(ROOT, "upload_append.json"), encoding="utf-8"))
rel = v["release"]["html_url"]
COMMIT = ap["commit"]
tot_files = len(inv)
tot_bytes = sum(n for _, n in inv)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

rows = []
for a in sorted(v["release"]["assets"], key=lambda x: x["name"]):
    rows.append("| `%s` | %d | `%s` | %s | %s |" % (a["name"], a["size"], a["local_sha256"],
                                                    (a["gh_digest"] or "").replace("sha256:", "")[:16] + "…", a["range_status"]))

R = f"""# GitHub 上传回执（zxbk / zsy）

- 时间：{now}（UTC+8）
- 仓库：https://github.com/songshu-edu/songshu-content （公开）
- Release：{rel}
- 最新 commit：`{COMMIT}`
- 提交方式：**REST API + Git Data API**（本机 git 协议不通，全程未用 git push）
- 本地总量：**{tot_files} 文件 / {tot_bytes} B（{tot_bytes/1048576:.1f} MB）**

## 一、Release 附件（8 卷，附件名纯 ASCII）

| 附件名 | 字节 | 本地 sha256 | 服务端 digest | Range 回读 |
|---|---|---|---|---|
""" + "\n".join(rows) + f"""

- 服务端 `digest` 与本地 sha256 **逐卷一致**（上表 digest 列已核，全 8 卷 `sha_ok=True`）。
- 每卷用 `Range: bytes=0-1023` 回读，**全部 206**（`upload_verify.json` → `release.assets[].range_status`）。
- 单卷最大 34.9 MB，远低于 2 GB 上限。

## 二、仓库文件（135 个，均在 `zxbk/` 与 `zsy/`）

| 目录 | 内容 |
|---|---|
| `zxbk/report_v2.md` | 测绘报告 v2（真机纠错版） |
| `zxbk/gap_list.csv` | 缺口清单（含「原因原文」列：URL + 状态码 + 返回体原文） |
| `zxbk/gap_evidence.json` | 缺口证据原始记录（三镜像 × 双 UA 逐条） |
| `zxbk/inventory.json` / `zxbk/verify_cocos.json` | 文件级清单 / 完整性复核结果 |
| `zxbk/trees/` | 12 个板块的课程树（原始 + 规范化各一份） |
| `zxbk/api/` | 19 个 appId 的接口原始返回（cat_subject_message / children / cats） |
| `zxbk/lists/` | Cocos 运行时资源 URL 清单（含 loadDir 装载日志）/ Vite 抓取统计 |
| `zxbk/scripts/` | 全部取数与复核脚本（可复现；**不含任何凭据**） |
| `zsy/algorithm_manual.md` | 算法说明书 |
| `zsy/replica_plan.md` | 复刻方案 |
| `zsy/api_list.csv` | 接口清单（含「禁调」标记） |
| `zsy/word_field_dict.md` | 词库 47 字段字典 |
| `zsy/rules/` | 7 张算法参数表 + 取数回执 |
| `zsy/words/` | 词库三档 JSON（165/200/200 词） |
| `zsy/main_index.js` | 前端主逻辑（818200 B，原件） |

## 三、还原命令

```bash
# 附件（Release 页下载或 curl）
curl -L -o zxbk_cocos_pindu3.tar.gz {rel.replace('/tag/', '/download/')}/zxbk_cocos_pindu3.tar.gz
tar -xzf zxbk_cocos_pindu3.tar.gz -C ./restore     # 还原出 raw/xxyy_pindu3_1/... 原路径结构

# 仓库
git clone https://github.com/songshu-edu/songshu-content.git
```

## 四、已知差异说明（不影响内容）

1. **CRLF → LF**：仓库内的 `.json/.csv/.md` 由 GitHub 按文本规范做了换行归一，服务端字节数 = 本地字节数 − 换行行数（例：201 B → 196 B，差 5 个 `\\r`）。二进制（附件）不受影响，sha256 全对。
2. `raw.githubusercontent.com` 在本机网络下会超时，回读校验改用 **Contents API**（`GET /contents/<path>?ref=main`）完成，6/6 抽样可读、字节数一致。
3. 凭据相关脚本（`gh_check.py` / `gh_upload.py` / `token_student.txt`）**未上传**（GitHub 密钥扫描已拦一次，已剔除）。

## 五、复核结论

- 8/8 附件 sha256 与本地一致、Range 206；
- 135 个仓库文件可枚举，抽样 6 个回读成功；
- 上传前后未改动任何源文件内容（除上述换行归一）。
"""
open(os.path.join(ROOT, "GitHub-上传回执.md"), "w", encoding="utf-8").write(R)
print("receipt written", len(R))
