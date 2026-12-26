# 词库字段字典（AI 自适应提分词库 47 字段）

来源：`/gw/capp/api/eng/ai/v2/test/word/info?appCode=gzyy_zsy_1&stage=0001|0002|0003`（实测 165 / 200 / 200 词，每词 47 字段）
落盘：`zsy/words/stage0001.json`（250273 B）、`stage0002.json`（310503 B）、`stage0003.json`（296118 B）
样本词（`id=39`）：`if` / `/ɪf/` / `conj. 如果；假使；是否`

| # | 字段 | 类型 | 实测含义 | 我们的对应字段 |
|---|---|---|---|---|
| 1 | `id` | int | 词条主键（发音/资源路径用它取模） | `word_id` |
| 2 | `word` | str | 单词本体 | `word` |
| 3 | `wordMp3` | str | 发音文件名（`if.mp3` 形式） | 由 md5 规则现算 |
| 4 | `yinbiao` | str | 音标（`/ɪf/`） | `phonic` |
| 5 | `all_meaning` | str | 全部释义（含词性，多义全列） | `mean`（全） |
| 6 | `meaning` | str | 展示用释义（可能截断） | `mean`（主） |
| 7 | `yinjieC` | str | 音节拆分（连字符形式，`i=f`） | 新增 |
| 8 | `yinjieF` | str | 音节拆分（带音标形式） | 新增 |
| 9 | `zimuC` | str | 字母拆分（拼读用） | 新增 |
| 10 | `zimuF` | str | 字母拆分（带音标） | 新增 |
| 11 | `imgName` | str | 图片文件名（**规律未解开**，`{id}.jpg` 404） | `img` |
| 12 | `zhuji` | str | 助记内容 | 新增 |
| 13 | `collocation` | str | 搭配 | 新增 |
| 14 | `liju` | str | 例句（含目标词高亮） | `liju` |
| 15 | `liju_mp3` | str | 例句音频 | 新增 |
| 16 | `topic` | str | 话题分类（对应速记 1500 词的话题体系） | `topic` |
| 17 | `complex` | int/str | 词形变化综合标记 | 新增 |
| 18 | `thirdPerson` | str | 第三人称单数形式 | `forms.3sg` |
| 19 | `preterite` | str | 过去式 | `forms.past` |
| 20 | `past` | str | 过去分词 | `forms.pp` |
| 21 | `present` | str | 现在分词 | `forms.ing` |
| 22 | `comparative` | str | 比较级 | `forms.er` |
| 23 | `highest` | str | 最高级 | `forms.est` |
| 24 | `xiaoxue` | str/int | 是否/何时小学段可用 | `stage.primary` |
| 25 | `chuzhong` | str/int | 初中段 | `stage.junior` |
| 26 | `gaozhong` | str/int | 高中段 | `stage.senior` |
| 27 | `val` | num | **该词难度值**（选题窗口用） | `difficulty`（映射） |
| 28 | `dp1` | str | 深度学习第 1 步内容 | 新增 |
| 29 | `dp1Mp3` | str | 第 1 步音频 | —— |
| 30 | `dp2` | str | 第 2 步 | —— |
| 31 | `dp2Mp3` | str | 第 2 步音频 | —— |
| 32 | `dp3` | str | 第 3 步 | —— |
| 33 | `dp3Mp3` | str | 第 3 步音频 | —— |
| 34 | `dp4` | str | 第 4 步 | —— |
| 35 | `dp4Mp3` | str | 第 4 步音频 | —— |
| 36 | `dp5` | str | 第 5 步 | —— |
| 37 | `dp5Mp3` | str | 第 5 步音频 | —— |
| 38 | `dp6` | str | 第 6 步 | —— |
| 39 | `dp6Mp3` | str | 第 6 步音频 | —— |
| 40 | `dpPdf` | str | 深度学习讲义 PDF | 新增 |
| 41 | `wordSplit` | str | 单词切分（音节/字母级，拼写训练用） | 新增 |
| 42 | `grade_xx` | str | 小学适用年级 | —— |
| 43 | `grade_cz` | str | 初中适用年级 | —— |
| 44 | `grade_gz` | str | 高中适用年级 | —— |
| 45 | `wordVideo` | str | 词视频 | —— |
| 46 | `wordVideoCover` | str | 视频封面 | —— |
| 47 | `questions` | array | 该词关联题目（结构随题型变，实测多数为空数组） | `question[]` |

## 观察

- `dp1..dp6 + dpPdf` 是"6 步深度学习"的逐词内容，与 `copywriting.json` 的 step1~3 是两层东西：copywriting 是**流程文案**，dp1~dp6 是**单词语料**。
- `xiaoxue/chuzhong/gaozhong` + `grade_xx/cz/gz` 是两套学段标记，一套是"可用"，一套是"适用年级"，做跨学段筛选时以后者为准。
- 47 个字段里，我们真正需要的只有 12 个：`id/word/yinbiao/all_meaning/liju/topic/val/wordSplit/collocation/thirdPerson,preterite,past,present,comparative,highest` 的子集，其余是它们自己的内容运营产物。
- `val`（词难度）是唯一把词库和自适应算法缝合起来的字段——**我们必须给每个词算出一个难度值**，否则选题窗口无意义。
