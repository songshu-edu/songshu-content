# 「词汇阅读 AI 自适应提分」复刻方案（搬到松鼠教育学生端）

> 前置阅读：`zsy/算法说明书.md`（状态量、刻度、主链路、阈值）
> 目标：把对方的"val 单维度自适应"拆成我们 App 可直接落地的模块，明确「新建什么表 / 后端实现什么接口 / 前端做什么交互 / 词库怎么接 / 谁出题」。
> 原则：**只抄机制，不抄题库**（对方题库不可枚举，我们也不需要——我们有自己的 PEP 八册词库与课文语料）。

---

## 1. 结论先说

对方的自适应本质是「**一个标量 val + 一张年级刻度表 + 一个选题窗口**」，没有知识点粒度。搬到我们这里的正确做法**不是照抄 val，而是把 val 降维成"词级掌握度 + 卷级能力值"两层**：

- 保留它的外层体验（每周一轮、三步学案、提分曲线、折合分），因为这是用户能感知的部分；
- 内层换成我们自己的「词掌握度模型」，因为我们有 8 册结构化词库，做得到比它细；
- 题目全部自建（词→例句→题 三件套可以用脚本批量生成 + 人工抽检）。

工作量分解见 §7，可直接排期。

---

## 2. 三层架构对照

| 层 | 对方实现 | 我们怎么做 | 复用度 |
|---|---|---|---|
| 能力值层 | `val` 单标量，0~4630，按年级 max_ability 分段 | `StudentAbility`：`val`（卷级）+ `valWord`（词级均值）双值；`val` 仍按 0~4630 同刻度，便于直接套用它的 `period_ability` 折合分锚点 | **高**（刻度表可直接搬） |
| 选题层 | `search_rule`：val ± search_section 难度带内抽题 | 同机制，但抽题维度加一层"词是否已掌握"，用我们词库的 `difficulty` 字段当难度值 | **高** |
| 内容层 | 服务端推学案（题目不可枚举） | 本地生成：PEP 八册词 + 课文语料 → 例句/听写/选择/填空四类题 | **低**（完全自建） |
| 文案层 | `copywriting` 5 步学习法 | 复用结构，文案改写（我们主打"跟读/看图识词/挖空/听写"五功能，措辞要对齐） | 中 |

---

## 3. 我们要新建的数据表（App 本地 SQLite + 后端同步）

```sql
-- ① 学生能力态（对应对方 user/val + user/step + scheme/data 的合并）
CREATE TABLE stu_ability (
  uid            TEXT PRIMARY KEY,
  stage          TEXT,      -- 0001/0002/0003  对应小学/初中/高中
  grade          TEXT,      -- 0003..0013
  val_init       REAL,      -- 首测定级，终身不变
  val_cur        REAL,      -- 当前能力值
  val_max        REAL,
  re_test_val    REAL,      -- -1 = 无待复核
  turn_case      INT,       -- 学案轮次
  turn_follow    INT,       -- 追踪测轮次
  new_flg        INT,
  updated_at     INT
);

-- ② 每轮学案（对应 scheme/data 的 scheme[]）
CREATE TABLE stu_turn (
  uid TEXT, turn_no INT, kind TEXT,        -- learn / review / follow
  step_list   TEXT,        -- JSON: ["step1","step2","step3"]
  word_ids    TEXT,        -- JSON: 本轮词 id 列表（小学 20 / 初中以上 40）
  paper_id    TEXT,        -- 自适应卷 id
  val_down    INT,         -- 是否降档轮
  status      TEXT,        -- pending / doing / done
  PRIMARY KEY (uid, turn_no)
);

-- ③ 词级掌握度（我们比对方多出来的一层）
CREATE TABLE stu_word (
  uid TEXT, word_id TEXT,
  seen INT DEFAULT 0, right INT DEFAULT 0, wrong INT DEFAULT 0,
  last_seen INT, streak INT DEFAULT 0,     -- 连续答对次数
  mastery REAL DEFAULT 0,                  -- 0~1，见 §4 公式
  PRIMARY KEY (uid, word_id)
);

-- ④ 作答明细（对应 scheme/test/result 的上行数据）
CREATE TABLE stu_answer (
  uid TEXT, turn_no INT, qid TEXT, word_id TEXT,
  qtype TEXT,          -- listen / choose / cloze / spell
  correct INT, cost_ms INT, ts INT
);
```

后端另需：`ability_param`（grade_ability / search_rule / period_ability / target_rule 四张参数表的服务端版本，按 `appCode` 分环境）、`dict_word`（词库，已有）、`paper`/`question`（题目，自建）。

---

## 4. val 模型怎么落到我们的词库上

### 4.1 词级掌握度（新增，对方没有）

```
mastery(w) = 0.55 * acc(w) + 0.25 * recency(w) + 0.20 * streak(w)
  acc(w)     = right(w) / max(1, seen(w))                       # 正确率
  recency(w) = exp(-Δt_days / 7)                                # 7 天半衰
  streak(w)  = min(1, streak(w) / 3)                            # 连对 3 次封顶
```
`mastery >= 0.85` 视为"已掌握"，进入长间隔复习；`< 0.4` 视为"生词"，本轮必练。

### 4.2 卷级 val（沿用对方刻度，便于直接套折合分）

```
每次一轮结束：
  delta = +90 * (acc_turn - 0.75) / 0.25   if acc_turn >= 0.75     # 对应 increase_ratio=90
  delta = -40 * (0.75 - acc_turn) / 0.75   if acc_turn <  0.75     # 对应 decline_ratio=40
  val_cur = clamp(val_cur + delta, 0, max_ability(grade))
```
- `max_ability(grade)` 直接抄对方 10 行表（295/535/783/919/1200/1500/2236/2650/3150/4630），**一次性常量，改代码即可，不必上表**。
- 折合分用 `period_ability` 三学段锚点线性插值（小学 6 点 / 初中 7 点 / 高中 6 点），文案统一写"折算分"。
- 跨学段升级线：919 / 2236 / 4630（对应 MaxValXX/CZ/GZ），判断式照抄对方的 getter 逻辑（幂等、实时算）。

### 4.3 与我们词库的对接

| 我们已有 | 用法 |
|---|---|
| PEP 八册词条（`word/phonic/mean/例句`） | 直接映射对方 47 字段里的 `word/yinbiao/meaning/liju`，其余字段我们不需要 |
| 五功能（跟读/看图识词/看词识图/挖空/听写） | 直接作为 `qtype` 的四个来源：跟读→`listen`、看图识词/看词识图→`choose`、挖空→`cloze`、听写→`spell` |
| 词频/单元序 | 当"难度"初值：`difficulty = 0.3 + 0.7 * (册序*单元序归一化)` |
| 课文语料 | 出"语境理解"题（对应对方"自适应真题练"里结合上下文猜词义） |

---

## 5. 后端要实现的接口（与对方一一对应，但简化）

| 我们 | 对应对方 | 说明 |
|---|---|---|
| `GET /adaptive/state` | `user/step` + `user/val` | 一次返回 stage/grade/val_*/turn_*/new_flg，省一次请求 |
| `POST /adaptive/first-test` | `user/first/val` | 首测定级：20 题（小学）/40 题（初中以上）自适应阶梯，答对升档答错降档，收敛出 val_init |
| `GET /adaptive/turn?no=N` | `scheme/data` | 返回本轮 step_list + word_ids + paper_id |
| `GET /adaptive/paper?turn=N` | `scheme/info/word/paper` + `info/item` | 一次给整套卷（我们不需要单题接口，题量小） |
| `POST /adaptive/submit` | `scheme/test/result` + `val/reduce` | **合并成一个写接口**，服务端内部跑 §4 公式并回写 val，客户端只读结果 |
| `GET /adaptive/report` | `study/result` + `val/record` | 看板：起点/当前/提分曲线/词量/正确率 |
| `GET /adaptive/params` | 7 张 json 表 | 参数下发改成接口（带版本号），不再静态 json |

比对方少的：`history/result`（对方 404，我们不做）、`wrongWord`（我们有错题本就够）、`stat/day`（合并进 report）。

---

## 6. 前端交互（学生端要做的事）

1. **首测入口**：首页「AI 自适应提分」卡 → 定级测（可不计时、20 题、带进度条）→ 出"你的起点能力值 XXX / 折算 XX 分"。
2. **每周一轮**（对应对方 1 周 2 轮学案）：3 步卡片「个性化词汇学(15min) → 单词四步抄默写(25min) → 自适应真题练(20min)」，每步有完成态勾。
3. **学词页**：直接复用我们现有五功能组件，词量按 `word_count`（20/40）切。
4. **自适应卷**：题难度按 `search_rule` 窗口在 val 附近抽；同卷内做"答对下一题升 0.3 档、答错降 0.5 档"的微调（对方是每轮整体调，我们做卷内微调体验更好）。
5. **结算页**：本次 val 变化（+90/-40 风格）、折合分、掌握词数、下轮预告。
6. **看板**：曲线（val/turn）+ 折合分 + 目标分差值（用 `target_rule` 逻辑：想考 90 分还差多少）。
7. **追踪测**：每 4 轮插一次（对方 N 未知，我们定 4），只测已学词 + 同难度新词，用于校准 val，不涨不跌只校正。

---

## 7. 工作量分解（人日，按 1 人 8h 计）

| 模块 | 内容 | 人日 |
|---|---|---|
| 数据层 | SQLite 4 张表 + 迁移 + 与服务端同步协议 | 2 |
| 参数层 | 4 张参数表内置 + 版本化下发 | 1 |
| 首测定级 | 阶梯算法 + 页面 + 结果文案 | 3 |
| 学案编排 | turn 生成、三步推进、断点续做 | 3 |
| 自适应选题 | 窗口抽题 + 卷内微调 + 去重 | 3 |
| 批阅与 val | submit 合并接口、公式实现、边界（clamp/降档） | 2 |
| 看板 | 曲线、折合分、目标差 | 2 |
| 追踪测 | 触发、组卷、校准 | 1.5 |
| 题目生成管线 | 词→例句→四类题，脚本批量 + 抽检 | 5 |
| 联调/回归 | —— | 2 |
| **合计** | | **≈24.5 人日** |

（对比：纯照抄对方 7 接口 + 5 表 ≈ 15~20 人日，但拿不到题库，等于空壳；我们自建题库多花 5 人日，换来内容完全自主。）

---

## 8. 谁出题：我们的题从哪来

对方"题目是发给你的，不是你去查的"，所以**必须自建**。我们已有的原料足够：

1. **词级题**（占比 70%）：由 `dict_word` 自动生成
   - 听音选词：`wordMp3` + 4 个干扰项（同单元/同词性随机）
   - 看词选义 / 看义选词：`word` ↔ `meaning`
   - 挖空拼写：`word` 去元音比例 30%/50%/全缺 → 三档难度
   - 例句挖空：`liju` 里把目标词抹掉
2. **句级题**（占比 20%）：课文语料切句 → 单句完形 + 语序排列
3. **篇级题**（占比 10%）：把同单元 5~8 句拼成小短文 → 3 题（主旨/细节/词义猜测），复刻对方"自适应真题练"的形态

质量闸：脚本生成 → 规则校验（干扰项不得同义、不得跨词性、例句必须含目标词）→ 每单元抽 10% 人工过。
难度打标：`difficulty` 由 词频 × 词长 × 题型系数 三者合成，落在 0~1，供 `search_rule` 窗口使用。

---

## 9. 风险与取舍

| 风险 | 说明 | 取舍 |
|---|---|---|
| 照抄 val 会显得"太粗" | 单标量无法解释"哪个词不会" | 我们用 §4.1 词级层补，UI 上展示"已掌握 X / 待掌握 Y" |
| 对方 `increase_ratio=90` 偏激进 | 一轮最多 +90，容易"虚高" | 我们首版沿用，第二版按实测回归调（建议 +60/-40） |
| 折合分锚点是拍出来的 | `period_ability` 锚点无统计来源 | 我们沿用数值但 UI 措辞写"能力折算分"，不写"预测分数" |
| 追踪测间隔未知 | 对方 N 未在前端找到 | 定 4 轮，后续按数据调 |
| 题目质量 | 自动生成易出低质题 | 强制人工抽检 10% + 学生端"这题有问题"一键上报 |
