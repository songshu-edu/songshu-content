# 「词汇阅读 AI 自适应提分」算法说明书（逆向还原版）

> 对象：优学高手 · 小升初「词汇阅读AI自适应提分」（产品码 `gzyy_zsy_1`，API 侧 `appCode=gzyy_zsy_1`）
> 依据：前端主逻辑 `zsy/assets_main_index.fa4e5.js`（818200 B，Cocos `main` bundle）+ 7 张服务端参数表 + 10 类接口只读实测返回
> 口径：文中每个数字都标注了来源（代码字段名 / 表字段 / 接口返回），无估算。凡标「实测」即本机 HTTP 取回并落盘。

---

## 1. 一句话概括

这是一套**单维度能力值（val）驱动的循环刷词 + 自适应真题**系统：
先做一次定级测把学生压到一个「能力值」上 → 系统按能力值排「每周学案（一轮 3 步）」→ 学生学词、抄默、做自适应真题、系统批阅并把 val 加减 → 一轮结束推下一轮 → 每 4 轮左右插一次追踪测校准 → 看板展示「起点 val → 当前 val」的提分曲线和折合分数。
它没有真正的"知识图谱 + 多知识点掌握度"，**全部自适应都收敛在一个标量 val 上**，这一点对我们要不要照抄非常关键（见《复刻方案》第 6 节）。

---

## 2. 状态量字典（全部来自代码字段 / 接口返回）

| 状态量 | 出处 | 取值与含义 | 变化时机 |
|---|---|---|---|
| `val`（能力值） | `user/val` 返回 `val_cur/val_init/val_max/re_test_val`；对象内部 `_val` | 浮点标量。`-1` = 未测；正常区间按学段从 0 到 `max_ability`（见 §3）。代码里 `Val<=1000` 被判为 `Easy` | 每完成一轮学案 + 一次追踪测后由服务端重算；客户端只读 |
| `val_init` | `user/val.val_init` | 首测定级结果，终身不变（"起点"） | 首次定级写入后不变 |
| `val_cur` | `user/val.val_cur` | 当前能力值（"现在"） | 每轮批阅后 |
| `val_max` | `user/val.val_max` | 历史最高（用于看板最高点/降级保护） | 单调更新 |
| `re_test_val` | `user/val.re_test_val` | 待复核值，`-1` 表示没有待复核 | 追踪测触发时 |
| `stage` | `stage` ∈ `0001 小学 / 0002 初中 / 0003 高中` | 当前学段；词库三档也正好按这个码取 | 首测或跨学段升级时 |
| `grade` | `0003…0013`（跳过 `0010`） | 当前年级，直接决定取哪一档 grade_ability 行 | 学生改年级 / 升级 |
| `MaxStage`（计算属性） | 主 JS `Object.defineProperty(e.prototype,"MaxStage",{get:…})` | 「最远可达学段」，由 `MaxVal` 与三档上限比较得出（§5） | 每次读取时按当前 MaxVal 实时算 |
| `MaxValXX / MaxValCZ / MaxValGZ` | 同处 getter：`grade_ability` 表里 `grade_code=0006/0009/0013` 的 `max_ability` | 实测值 **919 / 2236 / 4630** | 参数表更新时 |
| `turn` | `user/step` 实测 `{turn_case:0,turn_follow:0,new_flg:0}` | `turn_case` = 学案轮次；`turn_follow` = 追踪测轮次；`new_flg` = 是否有新轮待开 | 每开一轮 +1 |
| `review` | `scheme/data.turnReview`、`user/step` 相关字段 | `0/1`，本轮是否需要「复习轮」（间隔复习插入） | 排学案时决定 |
| `Easy` | 主 JS getter | `Val<=1000` 布尔 | 派生 |
| `Highest` | 主 JS getter | `-1!==MaxVal && 0!==MaxVal && MaxVal>=MaxValGZ`，即已到高三上限 | 派生 |
| `Logon` | 主 JS getter `_logon` | 是否已登录（决定走本地态还是服务端态） | 登录 |

---

## 3. val 的刻度含义（关键：这不是"分数"，是"能力值"）

`grade_ability.json` 实测全文（`/h5_res_1/xkcp_common/gzyy_zsy_1/rules/grade_ability.json`，1148 B）：

| grade_code | 年级 | max_ability（该年级能力上限） | decline_ratio | increase_ratio | word_count（每次学案词量） |
|---|---|---|---|---|---|
| 0003 | 三年级 | 295 | 0 | 90 | 20 |
| 0004 | 四年级 | 535 | 40 | 90 | 20 |
| 0005 | 五年级 | 783 | 40 | 90 | 20 |
| **0006** | **六年级** | **919** → 即 `MaxValXX`（小学上限） | 40 | 90 | 20 |
| 0007 | 七年级 | 1200 | 40 | 90 | 40 |
| 0008 | 八年级 | 1500 | 40 | 90 | 40 |
| **0009** | **九年级** | **2236** → 即 `MaxValCZ`（初中上限） | 40 | 90 | 40 |
| 0011 | 高一 | 2650 | 40 | 90 | 40 |
| 0012 | 高二 | 3150 | 40 | 90 | 40 |
| **0013** | **高三** | **4630** → 即 `MaxValGZ`（高中上限） | 40 | 90 | 40 |

- `increase_ratio=90 / decline_ratio=40`：一轮表现好最多把 val 往上抬 90 个单位、表现差最多往下压 40 个单位（**上不封顶快、下砍一半**，是典型的"鼓励型"设计）。
- `word_count`：小学每轮 20 词、初中以上每轮 40 词，直接等于学案词量。
- 早前记录的「0003=99 / 0004=100 / 0005=184 … 0013=1386.46」来自另一个接口 `v3/grade/val/list`（11 档），那是**系统给出的参考/均值 val 样本**，不是上限；两者别混。上限看 `grade_ability`，用户态看 `user/val`。

val → 分数（家长看的"折合分"）由 `period_ability.json` 实测表插值得到：

| 学段 | ability → score 锚点 |
|---|---|
| 小学 | 0→20, 150→40, 350→55, 650→70, 1000→90, 1400→100 |
| 初中 | 0→25, 450→50, 700→65, 1100→75, 1400→90, 1600→105, 2200→120 |
| 高中 | 0→30, 700→60, 1000→70, 1500→85, 2000→105, 2500→115 |

val → 自适应选题跨度由 `search_rule.json`（346 B）决定：

| ability 阈值 | search_section | 含义 |
|---|---|---|
| 200 | 0 | 0–200 段不扩，直接同档题 |
| 400 / 600 / 800 / 1000 | 100 / 200 / 300 / 400 | 每条门槛 +100 的搜索窗口 |
| 4635 | 500 | 上限段固定 500 窗口 |

即：**选什么难度的题 = 在 val 附近 ±search_section 的难度带里抽**。`target_rule.json`（41 条，7134 B）是「目标分换算表」：给定当前 ability 与期望考试分数（70/90/100），给出需要的 `target_ability`，用于"想考 90 分还需涨多少"的文案与目标设定。

---

## 4. 主链路（每一环的触发条件）

```
① 首测定级（FirstVal）
   触发：user/val 返回 val_cur == -1（未测）
   动作：POST /v2/user/first/val 提交定级测结果（写接口，本次未调）
   结果：写入 val_init = val_cur = 定级值，写 v3/grade/val/list 档位
        ↓
② 排周学案（DATA）
   触发：每轮开始，客户端 GET /v2/scheme/data?turn=N  (turn=1 实测返回 {turn:1,turnReview:0,turnValDown:0,scheme:[]})
   结果：返回本轮 scheme（学案步骤序列）+ turnReview（是否复习轮）+ turnValDown（是否降档）
        ↓
③ 学词 / 抄默 / 自适应真题（WORD / PAPER / ITEM）
   - /v2/paper/test/word  取本轮词单（词条来自 test/word/info 词库）
   - /v2/scheme/info/word/paper  取自适应真题卷
   - /v2/scheme/info/item  取单题
   步骤文案见 copywriting.json：step1 个性化词汇学(15min) → step2 单词四步抄默写(25min) → step3 自适应真题练(20min)（另有 diagnosis 水平诊断 / lexicology 词汇线上学 / dictation 词汇抄默写 / check_the_answers 真题核对答案 四段）
        ↓
④ 批阅 + 调 val（RESULT / REDUCE）
   - /v2/scheme/test/result  提交本轮作答（写）
   - /v2/user/val/reduce     val 加减（写）—— 本次严禁调用
   规则：好 → +increase_ratio(90)；差 → -decline_ratio(40)；降档信号 turnValDown
        ↓
⑤ 推下一轮（TURNNEW / REVIEW）
   - /v4/turn/flg/new   是否有新一轮
   - /v4/turn/review    进入复习轮
   - /v4/turn/review/ok 复习轮确认
   触发：当前轮 step 走完 new_flg=1
        ↓
⑥ 追踪测（FOLLOWINFO）
   - /v2/follow/word/info 追踪测词表；/v2/test/word/info 普通测词表
   触发：turn_follow 到期（每 N 轮一次校准，N 由服务端下发，前端未见常量）
        ↓
⑦ 看板（STUDYRESULT / STATWORD / val/record）
   - /v2/study/result   实测返回 {val_init,val_cur,word_up,vocab_up,turn,scheme,follow,big,small,rate,day}（新账号全 0）
   - /v4/user/stat/word 词量统计；/v2/user/val/record 曲线点 [{turn:0,val:0}]
   - /v4/user/stat/day  日统计（实测 []）
```

要点：**"提分"这个动作只发生在 ④，且只在服务端**。客户端拿到的是新 val，自己不算。

---

## 5. 跨学段升级判断（从代码里抠出的原文逻辑）

主 JS 里 `MaxStage` 是一个 getter，伪代码（原文照译，`u.default.I.Config` 即当前用户配置）：

```js
get MaxStage() {
  if (MaxVal === -1 || MaxVal === 0) { console.error("数据异常!"); return this._maxStage; }
  if (Stage === "0001") {                       // 小学
    if (MaxVal <= MaxValXX) return "0001";      // ≤919   仍在小学
    if (MaxVal <= MaxValCZ) return "0002";      // ≤2236  可升初中
    if (MaxVal <= MaxValGZ) return "0003";      // ≤4630  可升高中
  }
  if (Stage === "0002") {                       // 初中
    if (MaxVal <= MaxValCZ) return "0002";      // ≤2236
    if (MaxVal <= MaxValGZ) return "0003";      // ≤4630
  }
  ...
}
```

- 阈值全部来自 `grade_ability.json` 的 `max_ability`（**919 / 2236 / 4630**），改表即可改升级线，不用改前端。
- 判断是**幂等实时计算**（每次读都算一遍），不是一次性写入；所以学生改年级、后台改表都会立刻影响"最远可达学段"。
- 另一处相关限制：`Easy = Val<=1000`，小学段几乎所有学生命中 `Easy`，用于前端降难度展示。

---

## 6. 七张参数表（全部已落盘 `zsy/rules/`）

| 文件 | 实测字节 | 类型 | 作用 | 关键字段 |
|---|---|---|---|---|
| `score_raise.json` | 551 | 字典（按产品码） | 提分口径：几周、涨多少 | `appCode / week=8 / desc="1周2轮学案" / raise=20`；6 个产品码各一条（小学/初中/高中 × 新授/冲刺） |
| `copywriting.json` | 4103 | 字典 | 全部文案与学习法步骤 | `step1/step2/step3`（三步学习法）、`diagnosis/lexicology/dictation/check_the_answers`；正文含 `[IMG]xx.png[/IMG]` 占位符 |
| `period_ability.json` | 1006 | 数组 | val→折合分 锚点表 | `period / ability / score`（学段 × 6~7 个锚点） |
| `aporia_ability.json` | **2（`[]`）** | 数组 | 学习力-难点 表 | **实测为空数组**，线上未启用 |
| `grade_ability.json` | 1117 | 数组(10) | 年级能力上限/增减幅/词量 | `grade_code / max_ability / decline_ratio / increase_ratio / word_count` |
| `target_rule.json` | 7134 | 数组(41) | 目标分→目标能力值 | `period / ability / target_ability / target_score / target_score_desc / tips` |
| `search_rule.json` | 316 | 数组(6) | 自适应选题窗口 | `ability / search_section / remarks` |

> 取数时 7 张全部 200。注意 `aporia_ability.json` 只有 2 字节的 `[]`——**这是"表在但内容空"，不是"没取到"**。

---

## 7. 词库三档结构（`zsy/words/`）

| 档 | 接口 | 实测词数 | 实测字节 | 文件 |
|---|---|---|---|---|
| `stage=0001` 小学 | `/v2/test/word/info?appCode=gzyy_zsy_1&stage=0001` | 165 | 250273 | `words/stage0001.json` |
| `stage=0002` 初中 | 同上 `stage=0002` | 200 | 310503 | `words/stage0002.json` |
| `stage=0003` 高中 | 同上 `stage=0003` | 200 | 296118 | `words/stage0003.json` |

合计 565 条（去重 526），每词 **47 字段**，字段字典见 `zsy/词库字段字典.md`。
词发音 URL 规律已实测可拼：`/h5_res_1/gzyy_zsy_1/res/{id%300}/{id}/{md5(word)}.mp3` —— 526 个唯一词的发音**全部 200 取回**（`zsy/audio/`，11.3 MB）。图片命名（`{id}.jpg`）实测 404，图片文件名规律仍未解开（记入缺口）。

---

## 8. 只读接口实测底账（本次全部 200 或已定性）

| 接口 | 方法 | 实测返回 |
|---|---|---|
| `/v2/user/step` | GET | `{turn_case:0,turn_follow:0,new_flg:0}` |
| `/v2/user/val` | GET | `{date_init:"",re_test_val:-1,val_cur:-1,val_init:-1,val_max:0}` |
| `/v3/grade/val/list` | GET | 11 档参考 val：0003=99 … 0013=1386.46 |
| `/v2/test/word/info?stage=` | GET | 165/200/200 词 |
| `/v3/test/word/info?grade=` | GET | 0003..0009 = 26/23/43/32/49/69/37 词 |
| `/v2/scheme/data?turn=1` | GET | `{turn:1,turnReview:0,turnValDown:0,scheme:[]}` |
| `/v2/study/result` | GET | 全 0（新账号无进度） |
| `/v2/turn/result` | GET | `data:null` |
| `/v2/user/val/record` | GET | `[{turn:0,val:0}]` |
| `/v4/user/stat/day` | GET | `[]` |
| `/v4/turn/review/ok` | GET | `{"code":40001,"msg":"参数错误"}`（缺参，非不存在） |
| `/s/qwrongbook/v1/wrongWord?type=27&limit=5&start=0` | GET | 分页体 `{total:0,list:[],pageNum,pageSize,pages}` |
| `/v2/history/result` | GET | **`404 page not found`**（服务端未部署，不是权限问题） |

写入类（`/v2/user/val/reduce`、`/v2/scheme/test/result`、`/v4/turn/review`、`/v4/turn/flg/new`、`/v4/user/stat/word`、`/t/improve/en/homework/v1/setStatus`、`/t/questions/v1/sys/createLearningPlan` 等）**一个都没调**，清单见 `zsy/接口清单.csv` 的「禁调」列。

---

## 9. 拿不到的部分（如实登记）

1. **题库全集不可枚举**：学案只对"当前账号 + 当前轮次"下发；唯一分页接口是错词本；试卷接口要 `code`，而 code 只能由做题流程产生。→ 结论：**题目是服务端推给你的，不是你能去查的**。这不是"源站没有题库"，是"没有 Authorized 枚举入口"。
2. `history/result` 服务端 404（三镜像同）。
3. `aporia_ability` 空表。
4. 词条图片文件名规律未知（`{id}.jpg` 404）。
5. 追踪测的 N 轮间隔常量未在前端找到（服务端下发）。

---

## 10. 复刻要看的最小闭环

如果只抄"能跑"的最小集：`val` 单状态量 + `grade_ability`（上限/增减幅/词量）+ `search_rule`（选题窗口）+ `period_ability`（折合分）+ 三步学案循环 + 追踪测校准，一共 5 张表、7 个接口、1 条循环。
`target_rule` / `score_raise` / `copywriting` 是"包装层"（目标设定、营销口径、学习法文案），可以后置。
`aporia_ability` 直接不用。

具体到我们产品怎么落，见 `zsy/复刻方案.md`。
