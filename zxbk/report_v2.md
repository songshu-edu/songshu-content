# 优学高手 · 学生端英语专项板块 + AI 自适应提分 取数报告 v2（真机纠错版）

> 生成时间：2026-12-26　设备：学生端 HA2CQEY6（1600×2560）　App：`com.zzvcom.uxin.yxgs`
> 本版**重写**，不复用 v1 稿。v1 中基于错误前提的 4 条结论已全部作废（见 §0）。
> 交付根目录：`D:\YxgsCapture\_zxbk\`　仓库：`songshu-edu/songshu-content`（`zxbk/` + `zsy/`）
> 取数原则：只读、不调写接口、不改包不注入、全程本机算力、每个数字有实测来源。

---

## 0. v1 结论作废清单（用户真机核实后纠正）

| # | v1 的错误结论 | 真机事实（本版采用） |
|---|---|---|
| 1 | 巧写高分作文 = 语文 `xxyw_qxtbxz_1` | 是英语卡，**appId `xxyy_mfzwl1_1`**，H5 壳 `yy_xgnyy`，bookId `1118260346194717731`，5 个 Part 按写作话题分篇，每话题 3 环节 |
| 2 | 提分系统课"未定位" | 在首页「小升初」区，3 门课，卡面"精准锁定427个考点"；**427 是营销口径，实际考点树 87 个**（8+67+12） |
| 3 | 核心考点通关 = 初中 `czyy_7/8/9yfkdtg_1` | 是「小升初核心考点通关」，原生 `SubPageComponentActivity` 三阶：**47 / 20 / 20 = 87 考点**，课程页走 `tqmsui_english_grammar?action=xxyy_kdtg_jcbh|zdgf|yztz` |
| 4 | 趣味语法课 = 42 章 84 课 | 点进去标题是「小学语法」，**只有 2 门**：趣味语法课（初级，4-6 年级，38 天）+ 小学语法（高级，小升初词法时态句法）。42 章 84 叶是课程树里另一条线（`6539940740965296749`），不是这张卡的内容 |

---

## 1. 交付总览（实测）

| 项 | 数值 | 来源 |
|---|---|---|
| 落盘文件总数 | **2331** | `inventory.json` |
| 落盘总量 | **78.7 MB**（82552305 B） | 同上 |
| Cocos 整包 | 4 个应用，1169+100+99+23 = **1391 文件 / 47.7 MB** | `lists/*_urls.json` + 磁盘对账 |
| H5/Vue 壳 | 8 个壳，**320 文件 / 14.4 MB** | `lists/*_vite.json` |
| 接口目录数据 | 19 个 appId，**44 个 JSON** | `api/` |
| 课程树 | 12 个板块，24 个文件 | `trees/` |
| AI 算法资产 | 7 参数表 + 3 档词库(565 词) + 526 发音 mp3(11.3 MB) + 主逻辑 JS(818200 B) | `zsy/` |
| 完整性对账 | 资源点 vs 落盘：**缺 0 个** | `verify_cocos.json` |

---

## 2. 15 张卡逐张对照（卡片名 → 页面标题 → 内容构成 → 形态 → 证据）

### ① 学科专项提升区（5 张）

| 卡片 | 点进去的真实标题 | 内容构成（实测） | 形态 | 证据 |
|---|---|---|---|---|
| 自然拼读 | **自然拼读系统课** | L1 字母拼读基础（26 字母发音 + 104 核心词，1-3 年级）；L2 语音系统学（3-4 年级，**共 11 讲（全）**，Unit1 Short Vowel a … Unit11）；L3 拼读法记单词（4-5 年级，60 个辅音组合）；底部横幅「自然拼读课 适合6年级」 | L1/L2 = 原生 SubPage（`courseDetail?item={"bookId":…}`）；**L3 = Cocos 独立包 `xxyy_pindu3_1`** | 真机 c01_pindu 截图 + `courseDetail` bookId 5586016822212654757 / 5948341294095367308；L3 整包 1169 文件 36.17 MB |
| 国际音标 | **国际音标** | 妙学国际音标（零基础/图解+口诀+小游戏）；学音标 记单词（3-7 年级）；国际音标精品课（Mia老师，1-9 年级）；妙学48个国际音标直播课（3月16-26日 周一至周五 19:00-20:00） | 原生 SubPage + 3 个壳（`xxyy_yinbiao_1`/`czyy_yinbiao_1`/`gzyy_gjyb_1`） | 真机 c01b；三壳资源清单**逐字节一致**，只取一份：100 文件 / 7.12 MB / 83 资源点 |
| 速记必备1500词 | **速记小学必备1500词** | **30 个 Unit**：Unit1-5 高频词，Unit6 起按话题（个人情况…Unit28 数字与科技 / 29 世界与环境 / 30 情绪情感与表达）；**30 个 Unit 里 29 个带"学科vip"锁** | H5（Vue3 壳 `tbzzx_ht_1`，appId `xxyy_htchsj_1`，bookId `8537768864876295651`） | 真机 d_htchsj + `get_subject_cats` 树 30 叶/30 模块；壳 6 文件 0.90 MB |
| 趣味语法课 | **小学语法**（不是"42章84课"） | **只 2 门**：趣味语法课（初级语法，4-6 年级，38 天搞定小学必备基础语法）+ 小学语法（高级语法，小升初词法时态句法，能力提升至 8 年级） | 原生 SubPage；点单门进课程树（bookId `6539940740965296749`，127 节点/42 章/84 叶） | 真机 c02_grammar/c02_grammar2 + 课程树 |
| 巧写高分作文 | **巧写高分作文** | **5 个 Part，68 个环节**：Part1 写人篇（Introduce myself 自我介绍 / Family members 家庭成员 / Classmates and friends 同班同学和朋友 / My teachers 我的老师…），Part2 叙事篇（Family life / School life / Daily activities…）…；每话题固定 3 环节：**写作任务单 → 牛刀小试 → 作文挑战**；68 叶中 44 叶带 vip 锁 | H5（壳 `yy_xgnyy`，appId `xxyy_mfzwl1_1`，bookId `1118260346194717731`） | 树 `trees/xxyy_mfzwl1_1_1118260346194717731.json`；壳 32 文件 2.71 MB |

### ② 小升初区（4 张）

| 卡片 | 真实标题 | 内容构成 | 形态 | 证据 |
|---|---|---|---|---|
| 高分词闪过 | **小升初高分词汇闪过** | 28 天，四个 tab（高频考词/易混淆词/重点短语/核心句型）；树 = **4 模块 / 28 叶**，按词类走：名词(1)(2)(3)(4)… 末三叶：时态与语态 / 形式主语与连接词 / 其他句式；28 叶中 22 叶 vip 锁 | **Cocos 包 `xxyy_xscgfcsg_1`**：99 文件 / 2.88 MB / 92 资源点 | 整包已取 + `get_subject_cats` 树 |
| 提分系统课 | **小升初提分系统课** | 3 门课，**87 个考点**（详见 §3）；另有「学习指导」视频 banner（5年级备考·6年级冲刺·7年级领跑） | 原生 SubPage → 三门课均 H5（Vite 壳 `xxyy_xsctfk_jczs_1`/`_xscyf_1`/`_ydxz_1`） | 三门课树 8+67+12；三壳各 69/71/69 文件 2.15 MB |
| 核心考点通关 | **小升初核心考点通关** | 三阶卡片：基础必会（划片生冲重点班，每周3小时，16 周攻克 47 个必刷考点，2.7万）/ 中档高分（中等生冲一类校，每周2小时，10 周 20 个拔高考点，1.3万）/ 压轴挑战（优等生冲名校，每周2小时，10 周 20 个压轴考点，9717）；**合计 87 考点**；三阶分别 15/5/6 个模块，vip 锁 41/15/15 | 原生 `SubPageComponentActivity` → 点卡片进 `tqmsui_english_grammar/guide?action=xxyy_kdtg_{jcbh|zdgf|yztz}`（学习指导页 = rule.json + 6 张讲义图）→ 进入学习跳题库 | 真机 c03_cards 截图 + 三次 action 实测 + rule.json（718/721/721 B）+ 6 图全取 |
| 词汇阅读AI自适应提分 | **词汇阅读AI自适应提分**（banner 位） | `val` 单标量驱动的学案循环（详见 §4 与 `zsy/算法说明书.md`）：首测定级→排周学案→学词/抄默/自适应真题→批阅调 val→推下一轮→追踪测→看板；词库三档 165+200+200 词 | **Cocos 壳 `gzyy_zsy_1`**（23 文件 / 1.57 MB / 58 资源点）+ 7 张服务端参数表 | 整包 + 参数表 + 词库 + 526 发音全部落盘 |

### ③ 拓展区（6 张）

| 卡片 | 本轮结论 | 证据等级 |
|---|---|---|
| 牛津自然拼读 / 典范英语阅读 / 新概念英语1 / 新概念英语2 / 英语视听 / 英语晨读 | 卡名与位置在真机首页三次复核一致（拓展区 6 卡，2 列 3 行）；**逐卡点开的 appId 与内部构成本轮未取到**——操作到该步骤时学生端 HA2CQEY6 adb 掉线（offline，`adb reconnect` / `connect 127.0.0.1:5555` / `mdns services` 均失败），无法继续点击 | 卡名=真机实测；内容=**未取到，已登记缺口** |

> 说明：这 6 张卡不在平台课程目录里（对 376 个教材册节点与全部历史快照做过"典范/新概念/自然拼读/视听/晨读"关键词检索，命中 0 条），说明它们是独立第三方应用，必须真机点开才能拿 appId。**没有把它们写成"源站没有"。**

---

## 3. 重点一：提分系统课的「427 个考点」到底怎么组织

**结论：427 是营销口径，真实考点树是 87 个，且与「核心考点通关」的 47+20+20 完全吻合。**

三课实测（`get_subject_cats?bookId=`，全部 200）：

| 课 | bookId | 模块数 | 考点（叶）数 | 考点明细 |
|---|---|---|---|---|
| 小升初基础知识 | `8137061747737956134` | 2 | **8** | 语音 5：字母 / 音素与音标 / 音节 / 拼读规则 / 朗读规则；文化与常识 3：文化常识类 / 文化差异类 / 谚语习语。**8 叶全部 vip 锁** |
| 小升初语法 | `8137061747737955713` | 3 | **67** | 模块一 词法 35（1.名词的分类 … 35.词性综合运用）；模块二 时态 13（36.一般现在时(一) … 48.时态综合运用）；模块三 句法 19（49.There be … 67.句法综合运用）。59 叶 vip 锁 |
| 小升初阅读写作 | `8137061369780858977` | 3 | **12** | 阅读 9（阅读文体与策略 / 阅读题型与技巧(一)(二) / 选词填空 / 短文填空 / 完形填空 / 还原短文 / 情景交际 / 补全对话）；写作 2（书面表达(一)(二)）；解题方法 1（解题方法点拨）。10 叶 vip 锁 |
| **合计** | | 8 | **87** | |

与核心考点通关的三阶对账：

| 阶 | bookId | 叶数 | 模块 | vip 锁 | 首/末考点 |
|---|---|---|---|---|---|
| 基础必会 | `9061567992371307321` | **47** | 15 | 41 | 字母 / 音素与音标 … There be句型 / 祈使句 |
| 中档高分（"核心考点分层练—中档高分"） | `9061567992371307386` | **20** | 5 | 15 | 复合不定代词 / 连词 … 主谓一致(一)(二) |
| 压轴挑战 | `9061567923651811352` | **20** | 6 | 15 | 定语从句 / 宾语从句 … 记叙文写作 / 八大题型答题技巧 |
| 合计 | | **87** | 26 | 71 | |

**同源证据（强）**：87 = 87；且基础必会的 47 个考点里前 4 个（字母/音素与音标/音节/拼读规则）与"基础知识"课的 8 个考点完全同名。→ 判断：**提分系统课 = 按「课」组织的同一套考点；核心考点通关 = 同一套考点按「难度三阶」重新分组**。两处共用同一份考点数据，只是入口与分组不同。

所以「427」这个数字在考点树里找不到任何对应（87 ≠ 427，87×5 也不成立），只能解释为卡面营销文案。**报告此后一律写 87，并注明卡面写 427。**

---

## 4. 重点二：词汇阅读AI自适应提分的真实流程与内容来源

**一句话**：一个标量 `val`（能力值）驱动的循环刷词系统，"提分"这个动作完全发生在服务端，客户端只读。

流程（触发条件见 `zsy/算法说明书.md` §4）：

```
首测定级（val_cur == -1 触发）→ 写 val_init
   ↓
排周学案（GET /v2/scheme/data?turn=N，1 周 2 轮）
   ↓
三步学案：step1 个性化词汇学(15min) → step2 单词四步抄默写(25min) → step3 自适应真题练(20min)
   ↓
提交作答（写）→ 服务端算 val：好 +90 / 差 -40（increase_ratio / decline_ratio）
   ↓
推下一轮（/v4/turn/flg/new）；定期插追踪测（/v2/follow/word/info）校准
   ↓
看板：val_init → val_cur 曲线 + 折合分（period_ability 插值）
```

关键实测数字：

| 项 | 值 | 来源 |
|---|---|---|
| val 刻度上限 | 三年级 295 → 六年级 919（小学线）→ 九年级 2236（初中线）→ 高三 4630（高中线） | `grade_ability.json` |
| 每轮词量 | 小学 20 词 / 初中以上 40 词 | 同上 `word_count` |
| 每轮 val 增减 | +90 / -40 | 同上 `increase_ratio/decline_ratio` |
| 选题窗口 | val ± 0/100/200/300/400/500（按 ability 门槛 200/400/600/800/1000/4635） | `search_rule.json` |
| val→折合分 | 小学 0→20 分、1000→90 分、1400→100 分 | `period_ability.json` |
| 提分口径 | 8 周、1 周 2 轮学案、raise 20 | `score_raise.json` |
| 词库三档 | 165 / 200 / 200 词，每词 47 字段 | `test/word/info?stage=` |
| 内容来源 | ①词库=平台自有词条（含音标/音节/字母拆分/搭配/派生/6 步深度学习 dp1-dp6/视频）；②题目=服务端按 val 推（不可枚举）；③文案=copywriting.json | 词库 JSON + 接口实测 |

题目为什么拿不到（三条实证，不是猜）：`scheme/data?turn=1` 只返回当轮 scheme（新账号 `scheme:[]`）；唯一分页接口是错词本（`total:0`）；卷接口要 `code`，而 code 只能由做题流程产生 → **题目是发给你的，不是你去查的**。

---

## 5. H5 型板块：入口 static/config.js 与资源清单、可下载体量

| 壳 | 用途 | 资源点/文件 | 实测体量 | 入口 |
|---|---|---|---|---|
| `yy_xgnyy` | 巧写高分作文（appId `xxyy_mfzwl1_1`） | 32 文件 | **2.71 MB** | `/h5_release_1/yy_xgnyy/index.html`，`static/config.js` 里 `window.CDN_REMOTE_ORIGIN='https://l1rss.czbanbantong.com'`（H5_RES1 基址） |
| `tbzzx_ht_1` | 速记必备1500词（appId `xxyy_htchsj_1`） | 6 文件 | **0.90 MB** | 同上结构，Vue3 + `static/init.js` |
| `xxyy_xsctfk_jczs_1` | 提分·基础知识 | 69 文件 | **2.15 MB** | Vite（`type="module"`，`static/js/entry/xxyy_xsctfk_jczs_1-*.js`） |
| `xxyy_xsctfk_xscyf_1` | 提分·小升初语法 | 71 文件 | **2.15 MB** | 同上 |
| `xxyy_xsctfk_ydxz_1` | 提分·阅读写作 | 69 文件 | **2.15 MB** | 同上 |
| `tqmsui_english_grammar` | 考点通关做题壳（3 个 action 共用） | 19 文件 | **2.21 MB** | `/h5_release_1/tqmsui_english_grammar/index.html` |
| `tqmsui_junior_exam` | 初中题型通关壳 | 26 文件 | **2.94 MB** | 同结构 |
| `tqmsui/xkcp_common/xcgyy_yftfgl/{action}` | 考点通关 3 阶学习指导 | 3×7 文件（rule.json + 6 图） | **2.2 MB** | `/h5_res_1/xkcp_common/xcgyy_yftfgl/{action}/rule.json` |

**H5 侧可下载体量结论：8 个壳合计 320 文件 / 14.4 MB，已全量取回；每个壳的"内容"不在这 14.4 MB 里，而是运行时按 appId 走接口下发（课程树 + 每题图片/音频 URL），因此壳小、内容大且不可整包镜像。**

---

## 6. Cocos 型板块：整包与对账

| 应用 | bundle | 资源点（config paths） | 落盘文件 | 体量 | 对账 |
|---|---|---|---|---|---|
| `xxyy_pindu3_1`（自然拼读L3） | 18（internal/resources/bundle_1~4/DuJuXuanTu_1/KaiHuoChe_1/MaoMaoChong_1/TingYinBuCi_1/TingYinXuanTu_1/XuePinDuJiDanCi_1/ZiRanPinDu_GiveMeFive/BuQuanJuZi_1/HuiBen_1/ZiMi_1/ZRPD_Report_1/main） | **2065** | **1169** | **36.17 MB** | paths 2065 = 资源点全对；文件 1169 与运行时 URL 清单 1:1，缺 0 |
| `xxyy_yinbiao_1`（国际音标） | 3 | 83 | 100 | 7.12 MB | ✓ 缺 0 |
| `xxyy_xscgfcsg_1`（高分词闪过） | 3 | 92 | 99 | 2.88 MB | ✓ 缺 0 |
| `gzyy_zsy_1`（AI自适应壳） | 3 | 58 | 23 | 1.57 MB | ✓ 缺 0 |

> 资源点 2065 vs 文件 1169 的差是 Cocos 的 **json pack 机制**（多个 import 打进一个 pack 文件），不是丢文件——`verify_cocos.json` 里 `config_paths_total` 与 `on_disk_missing=0` 同时成立即为证。

Cocos URL 规则（本轮验证有效，含 native 版本号）：
`assets/{bundle}/import/{uuid前2}/{uuid}.{versions.import[1]}.json`、`assets/{bundle}/native/{uuid前2}/{uuid}.{版本hash}.{ext}`；native 的 hash 逐资源不同、静态推不出 → **必须借运行时**：本机 headless Chrome 打开页面 → `cc.assetManager.loadBundle(name)` + `bundle.loadDir('')` 触发全量加载 → 读 `performance.getEntriesByType('resource')` 得真实 URL 清单 → 再按清单落盘。脚本 `scripts/cocos_get.py`（可复现）。

---

## 7. 独立性复核结果

| 复核项 | 方法 | 结果 |
|---|---|---|
| 资源点对账 | 每个 Cocos 应用：config.paths 总数 vs 落盘文件 | 4/4 应用 paths 全对，**缺 0 文件**（`verify_cocos.json`） |
| Range 抽检 | 每应用随机 25~23 个资源 URL 发 `Range: bytes=0-1023` | 全部可用；返回 **206 或 200**（CDN 对部分小文件忽略 Range 直接回全量），**无 4xx/5xx** |
| 接口 total 对账 | `list_catalogue_by_parent` 的 `total` vs 实拉 `content` 条数 | **16/19 应用 total=1 拉 1 一致**；3 个节点（母壳 `tbzzx_ht_1`、Cocos 应用 `gzyy_zsy_1`、频道页 `8727789556765191791`）的 `cat_subject_message` 返回 **HTTP 200 但业务 `code:"500" message:"catalogue is not exist"`** —— 它们本就不承载课程目录，改用其 appId（如 `xxyy_htchsj_1`）即 200。详见 `缺口清单.csv` G17 |
| 树叶数与页面文案对账 | 自然拼读 L2 "共11讲（全）" vs 树 | 13 节点/11 叶 → 叶子数=讲数 ✓ |
| 考点数三角对账 | 提分三门 8+67+12 vs 考点通关 47+20+20 | 双侧均 87 ✓ |
| 词库与发音 | 526 唯一词逐个拼 mp3 URL | **526/526 全 200** |
| 参数表 | 7 张逐个双源双路径 | 7/7 200（`aporia_ability` 内容为 `[]`） |
| 写接口 | 全程 grep 请求日志 | **0 次调用**（`val/reduce`、`*/result`、`turn/*`、`setStatus`、`createLearningPlan` 均未触发） |

---

## 8. 缺口（完整版见 `缺口清单.csv`）

1. **拓展区 6 卡**的 appId 与内部构成：真机 adb 掉线，未取到 → `抓取失败待重试`。
2. **AI单词速记**整包：`xxyy_dcsj_1` 的 `_CCSettings` 无 `bundleVers`，`settings.js` 不存在（jsb 分支才有），bundle 名单拿不到 → 无法 loadDir 全量；产品码 `xxyy_zxdcsj_1` 双源均 404（非独立 H5 目录）。
3. **正片不开放**：自然拼读 L1/L2、趣味语法课的单讲视频/互动——`get_subject_cats` 有树，`find_by_id` 只回封面 png，`promoteInfo_by_id` 回 `{"data":{}}`，`play_list` 回 `{"list":[]}`，叶子 `itemDTOList` 为 `[]` → 判 `需授权账号`（结构在，正片未开放给本账号），**不是"源站没有"**。
4. **题库不可枚举**（自适应提分 / 考点通关 / 题型通关）：见 §4 三条实证。
5. `history/result` 三镜像均 404（服务端未部署）。
6. 词条图片文件名规律未解开（`{id}.jpg` 变体全 404，发音 mp3 规则正确）。
7. 追踪测间隔常数 N 在前端不存在（服务端下发）。
8. `cat_subject_message` 的业务码坑：母壳 `tbzzx_ht_1` / Cocos 应用 `gzyy_zsy_1` / 频道页 `8727789556765191791` 返回 **HTTP 200 + business code 500 `catalogue is not exist`**——按 HTTP 状态码判断"取到了"会误判，必须读 body 的 `code`。

> 上述每一条的**原始依据**（请求 URL、HTTP 状态码、返回体原文，三镜像 × 双 UA 各一行）都写在 `缺口清单.csv` 的「原因原文」列，入库线可据此自行分四类：付费墙挡住 / 源站没上线 / 本轮没取 / 声明了但 404。`本轮没取`（拓展区 6 卡，设备掉线）与`取不到`是分开记的两类，没有混写。

---

## 9. appId / bookId 对照表（本轮全部实测）

| 板块 | appId | 壳/形态 | bookId |
|---|---|---|---|
| 自然拼读 L1 | — | 原生 SubPage | 5586016822212654757（10 节点/8 叶） |
| 自然拼读 L2 | — | 原生 SubPage | 5948341294095367308（13 节点/11 叶） |
| 自然拼读 L3 | `xxyy_pindu3_1` | Cocos 18 bundle | — |
| 国际音标 | `xxyy_yinbiao_1` / `czyy_yinbiao_1` / `gzyy_gjyb_1` | Cocos（三份资产逐字节一致） | — |
| 速记必备1500词 | `xxyy_htchsj_1` | Vue3 壳 `tbzzx_ht_1` | 8537768864876295651（30 单元） |
| 趣味语法课（小学语法） | — | 原生 SubPage | 6539940740965296749（127 节点/42 章/84 叶） |
| 巧写高分作文 | `xxyy_mfzwl1_1` | H5 壳 `yy_xgnyy` | 1118260346194717731（5 Part/68 环节） |
| 高分词闪过 | `xxyy_xscgfcsg_1` | Cocos | 8537768864876296931（4 模块/28 叶） |
| 提分·基础知识 | `xxyy_xsctfk_jczs_1` | Vite | 8137061747737956134（8 考点） |
| 提分·小升初语法 | `xxyy_xsctfk_xscyf_1` | Vite | 8137061747737955713（67 考点） |
| 提分·阅读写作 | `xxyy_xsctfk_ydxz_1` | Vite | 8137061369780858977（12 考点） |
| 考点通关·基础必会 | `xxyy_kdtg_jcbh` | 原生 SubPage + `tqmsui_english_grammar/guide?action=` | 9061567992371307321（47 考点） |
| 考点通关·中档高分 | `xxyy_kdtg_zdgf` | 同上 | 9061567992371307386（20） |
| 考点通关·压轴挑战 | `xxyy_kdtg_yztz` | 同上 | 9061567923651811352（20） |
| AI 自适应提分 | `gzyy_zsy_1`（小学产品码 `xxyy_xsxsc8z_1` 仅作 appCode/参数表键，无独立 H5 目录） | Cocos | — |
| 名师导学 | `xxyy_dcsjmsdx_1` | Vite | 59663607672539895（7 叶：每课预习/每课复习/每日抗遗忘/周末复习/单元期中期末复习/单词PK/寒暑假预复习） |
| 初中·七年级语法考点通关 | `czyy_7yfkdtg_1` | 题库壳 `tqmsui_english_grammar?action=` | 9061567992371308123（9 模块/25 叶，22 锁） |
| 初中·题型高效通关 | `czyy_txgxtg_1` | 题库壳 `tqmsui_junior_exam?action=` | 193087797514960751（5 模块/55 叶，18 锁） |
| 小升初频道页 | `8727789556765191791` | 原生 | — |

---

## 10. 取数方法与可复现命令（脚本全在 `_zxbk\scripts\`）

```powershell
# ① Cocos 整包（枚举 + 下载）：对每个 app 先抓入口壳，再 enum → dl
python ent.py xxyy_pindu3_1
python cocos_get.py enum xxyy_pindu3_1 "https://l1rss.czbanbantong.com/h5_release_1/xxyy_pindu3_1/"
python cocos_get.py dl   xxyy_pindu3_1 10

# ② H5/Vue 壳全量分片
python vite_get.py yy_xgnyy 4000

# ③ 接口目录 + 课程树
python b_pull.py && python cat_stat.py <appId>...

# ④ AI 算法资产（7 表 + 词库 + 发音 + 主逻辑）
python zsy_get.py

# ⑤ 复核
python verify.py && python inv.py
```

依赖：`requests`、`websocket-client`、Chrome（headless）。所有请求均为公开 CDN / 只读接口，UA 统一 `Mozilla/5.0 (Linux; Android 11)…`。

---

## 11. 与 v1 报告的关系

v1 三件套（`_pano\专项板块测绘报告.md`、`_pano\专项板块_体量勘测.csv`、`_pano\自适应提分算法与接口分析.md`）中：**§0 列出的 4 条结论作废**；其余技术结论（Cocos URL 规则、config 结构、CDN 主机、接口键名 `content`、词库字段、接口全集）经本轮实测继续成立，已全部并入本稿。v1 的"427 考点""42章84课""语文巧写""提分系统课未定位"四处表述**不得再引用**。
