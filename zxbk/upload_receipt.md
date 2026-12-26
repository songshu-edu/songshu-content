# GitHub 上传回执（zxbk / zsy）

- 时间：2026-12-26 21:49（UTC+8）
- 仓库：https://github.com/songshu-edu/songshu-content （公开）
- Release：https://github.com/songshu-edu/songshu-content/releases/tag/zxbk-2024-2612
- 提交历史：https://github.com/songshu-edu/songshu-content/commits/main （本批次共 4 次提交：首次建档 → 主体文件 → 报告/缺口更新 → 回执与交接单）
- 提交方式：**REST API + Git Data API**（本机 git 协议不通，全程未用 git push）
- 本地总量：**2331 文件 / 82552305 B（78.7 MB）**

## 一、Release 附件（8 卷，附件名纯 ASCII）

| 附件名 | 字节 | 本地 sha256 | 服务端 digest | Range 回读 |
|---|---|---|---|---|
| `zsy_audio_526.tar.gz` | 4178866 | `54625b8e7714d94f48d501abf59b1334a02567cf545d12775d0c7f108bf86698` | 54625b8e7714d94f… | 206 |
| `zxbk_cocos_dcsj_shell.tar.gz` | 20095257 | `57ad3f0897835a5d7c527049e014e7dd1f50992131f12679337ce299e39e9ac9` | 57ad3f0897835a5d… | 206 |
| `zxbk_cocos_pindu3.tar.gz` | 34917544 | `8ee32b14126d92b3d26ca478990a0aae4f21e95bc9252529a395774f23fce4f9` | 8ee32b14126d92b3… | 206 |
| `zxbk_cocos_xscgfcsg.tar.gz` | 1774050 | `060f43fd0e771cbb24e8448a021a80ca84baf21d43062dd0e5edeee4a3d17d73` | 060f43fd0e771cbb… | 206 |
| `zxbk_cocos_yinbiao.tar.gz` | 5778660 | `3fbfce64e14fb187cef37941d85e7b479e3be07b48b205eb2276fd4e873a9f0c` | 3fbfce64e14fb187… | 206 |
| `zxbk_cocos_zsy_shell.tar.gz` | 605912 | `a69101bfacae8986e52326cf41a1ac67af1909029d7e31aab05bad103f6513d9` | a69101bfacae8986… | 206 |
| `zxbk_h5_shells.tar.gz` | 4865582 | `fd13879eafe3ce8cc45fbf0b7396c91645a4552e50b63304244aa118facd6ae6` | fd13879eafe3ce8c… | 206 |
| `zxbk_h5_xsctfk.tar.gz` | 3906842 | `636ba97cdffa3cdbeb348bedd4bacb820a59644550afbe8c9cae0d5ac647049b` | 636ba97cdffa3cdb… | 206 |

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
curl -L -o zxbk_cocos_pindu3.tar.gz https://github.com/songshu-edu/songshu-content/releases/download/zxbk-2024-2612/zxbk_cocos_pindu3.tar.gz
tar -xzf zxbk_cocos_pindu3.tar.gz -C ./restore     # 还原出 raw/xxyy_pindu3_1/... 原路径结构

# 仓库
git clone https://github.com/songshu-edu/songshu-content.git
```

## 四、已知差异说明（不影响内容）

1. **CRLF → LF**：仓库内的 `.json/.csv/.md` 由 GitHub 按文本规范做了换行归一，服务端字节数 = 本地字节数 − 换行行数（例：201 B → 196 B，差 5 个 `\r`）。二进制（附件）不受影响，sha256 全对。
2. `raw.githubusercontent.com` 在本机网络下会超时，回读校验改用 **Contents API**（`GET /contents/<path>?ref=main`）完成，6/6 抽样可读、字节数一致。
3. 凭据相关脚本（`gh_check.py` / `gh_upload.py` / `token_student.txt`）**未上传**（GitHub 密钥扫描已拦一次，已剔除）。

## 五、复核结论

- 8/8 附件 sha256 与本地一致、Range 206；
- 135 个仓库文件可枚举，抽样 6 个回读成功；
- 上传前后未改动任何源文件内容（除上述换行归一）。
