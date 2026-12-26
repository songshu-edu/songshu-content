# 交接单 · 优学高手英语专项板块 + AI 自适应提分（给入库线 o_0002loqAIB2）

- 交接时间：2026-12-26
- 交付人：取数线（本机 `D:\YxgsCapture\_zxbk\`）
- 接收：入库线 **o_0002loqAIB2**

## 1. 地址

| 项 | 地址 |
|---|---|
| 仓库 | https://github.com/songshu-edu/songshu-content |
| Release | https://github.com/songshu-edu/songshu-content/releases/tag/zxbk-2024-2612 |
| 提交历史 | https://github.com/songshu-edu/songshu-content/commits/main （本批次 4 次；附件与 Release 不随 commit 变化） |
| 目录约定 | `zxbk/` = 专项板块；`zsy/` = AI 自适应算法 |

## 2. 附件清单（8 卷，已 sha256 与 Range 206 双验）

| 卷 | 字节 | 内容 |
|---|---|---|
| `zxbk_cocos_pindu3.tar.gz` | 34917544 | 自然拼读 L3 整包（18 bundle / 2065 资源点 / 1169 文件） |
| `zxbk_cocos_dcsj_shell.tar.gz` | 20095257 | AI 单词速记 壳（3 内置 bundle / 1309 资源点 / 396 文件） |
| `zxbk_cocos_yinbiao.tar.gz` | 5778660 | 国际音标（83 资源点 / 100 文件，三份壳共用一套资产） |
| `zxbk_h5_shells.tar.gz` | 4865582 | 巧写壳 `yy_xgnyy` + 速记壳 `tbzzx_ht_1` + 两个题库壳 + 考点通关 3 阶讲义 |
| `zsy_audio_526.tar.gz` | 4178866 | 自适应词库 526 个发音 mp3（命名规则见 §4.4） |
| `zxbk_h5_xsctfk.tar.gz` | 3906842 | 提分三门课壳（Vite） |
| `zxbk_cocos_xscgfcsg.tar.gz` | 1774050 | 高分词闪过整包（92 资源点 / 99 文件） |
| `zxbk_cocos_zsy_shell.tar.gz` | 605912 | AI 自适应壳（58 资源点 / 23 文件） |

附件名**纯 ASCII**；解包后保留 `raw/<appKey>/...` 原始 CDN 路径结构，可直接按 URL 回查。

## 3. 仓库内容怎么看

| 路径 | 说明 |
|---|---|
| `zxbk/report_v2.md` | **主报告**：15 卡逐张对照、提分系统课 87 考点组织、AI 自适应流程、H5/Cocos 体量、复核结果、appId/bookId 对照表 |
| `zxbk/gap_list.csv` | **缺口清单**（17 条）：`类别` 列区分「本轮没取 / 取不到」；`原因原文` 列给 URL + HTTP 状态码 + 返回体原文（三镜像 × 双 UA 各一行），入库线据此分四类 |
| `zxbk/gap_evidence.json` | 缺口证据的结构化原始记录 |
| `zxbk/verify_cocos.json` | 完整性：每应用 `config_paths_total`（资源点）/ `on_disk_missing`（缺文件数=0）/ Range 抽样 206 数 |
| `zxbk/trees/*_tree.json` | 课程树（`books[].leaves` 是叶子名清单，`tags` 里 `学科vip` = 付费锁） |
| `zxbk/trees/<app>_<bookId>.json` | 同一棵树的规范化结构（`id/name/children[]`） |
| `zxbk/api/<appId>/` | 接口原始返回：`cat_subject_message.json`、`children.json`、`cats/<bookId>.json` |
| `zxbk/lists/<app>_urls.json` | Cocos 运行时真实资源 URL 清单 + `load_log`（每 bundle 装载资源数） |
| `zxbk/scripts/` | 全部脚本，可复现（`cocos_get.py` / `vite_get.py` / `b_pull.py` / `zsy_get.py` / `verify.py` / `gen_gap_csv.py`） |
| `zsy/algorithm_manual.md` | **算法说明书**：状态量字典、val 刻度、主链路触发条件、跨学段阈值（919/2236/4630） |
| `zsy/replica_plan.md` | **复刻方案**：表设计、接口、前端交互、点算落 PEP 词库、工作量 24.5 人日、出题管线 |
| `zsy/api_list.csv` | 接口清单（方法/参数/读或写/**禁调**标记） |
| `zsy/word_field_dict.md` | 词库 47 字段字典（含与松鼠教育字段的映射） |
| `zsy/rules/*.json` | 7 张算法参数表原件 |
| `zsy/words/stage000*.json` | 词库三档（165/200/200 词） |
| `zsy/main_index.js` | 自适应前端主逻辑原件（818200 B） |

## 4. 数据结构要点（入库前必读）

1. **业务码坑**：目录接口 HTTP 200 不代表成功，必须读 body 的 `code`。母壳 `tbzzx_ht_1` / Cocos 应用 `gzyy_zsy_1` / 频道页 `8727789556765191791` 返回 `code:"500" catalogue is not exist` —— 这三类节点不承载课程目录，别当成"空目录"。
2. **树结构**：`data.childList[]` 递归，叶 = `childList:[]`；叶子上的 `itemDTOList[].tagName=学科vip` 表示付费锁（各板块锁定比例见报告 §2）。
3. **考点数**：提分系统课 8+67+12=87；考点通关 47+20+20=87；两侧同源（同一份考点，按难度重新分组）。卡面"427"是营销口径。
4. **词发音**：`/h5_res_1/gzyy_zsy_1/res/{id%300}/{id}/{md5(word)}.mp3`（526/526 实测 200）；词条图片命名未解开（缺口 G14）。
5. **Cocos 整包**：`assets/{bundle}/import/{uuid前2}/{uuid}.{ver}.json` + `native/.../{uuid}.{hash}.{ext}`，native hash 逐资源不同，只能运行时获取（脚本已实现）。

## 5. 建议入库顺序

1. 先读 `zxbk/report_v2.md`（10 分钟看完 15 卡全貌）+ `zxbk/gap_list.csv`（决定哪些要补取）。
2. 内容侧：按 `zxbk/trees/` 建课程/考点表；`zxbk/api/` 保留原始返回做审计留痕。
3. 算法侧：`zsy/rules/` 7 张表 → 参数表；`zsy/words/` → 词库；`zsy/algorithm_manual.md` + `replica_plan.md` 给研发排期。
4. 资产侧：8 卷解包到对象存储，按 `raw/<appKey>/` 保持原路径，便于与 `zxbk/lists/*_urls.json` 对账。

## 6. 未交付/待补（不要当已交付）

- 拓展区 6 卡（牛津自然拼读 / 典范英语阅读 / 新概念英语1、2 / 英语视听 / 英语晨读）：**本轮没取**（学生端 HA2CQEY6 adb offline，非源站问题）。
- AI 单词速记的**子 bundle**（376 个教材册内容）：需真机 CDP 抓 bundle 名，壳已全取。
- 正片（自然拼读 L1/L2、趣味语法课单讲视频）：`需授权账号`（结构在、未对该账号开放）。
- 题库全集：`拿不到`（服务端按轮下发），复刻需自建题库（方案见 `zsy/replica_plan.md` §8）。

每条缺口的原因原文都在 `zxbk/gap_list.csv` 的「原因原文」列，可直接引用。
