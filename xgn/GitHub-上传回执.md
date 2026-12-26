# GitHub 上传回执 · 优学高手《新概念英语》四套素材 v1

- 执行时间：2026-12-26
- 账号 / 仓库：`songshu-edu / songshu-content`（公开）
- 仓库链接：https://github.com/songshu-edu/songshu-content （素材元数据在 `xgn/` 目录）
- Release 链接：https://github.com/songshu-edu/songshu-content/releases/tag/xgn-2024-2612
- Release 标题：《新概念英语》四套素材 v1　｜　tag：`xgn-2024-2612`
- 上传方式：GitHub REST API + uploads.github.com（**未使用 git push / git clone**，本机 git 协议不可用）
- 全程本地算力，未使用在线额度

---

## 一、Release 附件清单（14 个分卷，合计 1,092.6 MB）

| 附件名 | 套 | 字节数 | 大小 | sha256（GitHub 服务端摘要，与本地一致） |
|---|---|---|---|---|
| xgn1-part01.zip | 新概念一 | 100,663,296 | 96.0 MB | 7ac9518875c45bdaffe36a959874300664fb2effa48351c9cf141cadc05cff2a |
| xgn1-part02.zip | 新概念一 | 100,663,296 | 96.0 MB | ee0e18a3b2737f2cdc6ff0590efd32460d73a297991f2b4830a583b34c3906e5 |
| xgn1-part03.zip | 新概念一 | 100,663,296 | 96.0 MB | 1a73fde8045c4b501cfa5d4ba41c883cb4627998dd4d13d1031fa9da9e02cfbf |
| xgn1-part04.zip | 新概念一 | 100,663,296 | 96.0 MB | d296b5727bef110e7da1e1833858a34f4f9ccbcd2b9bab3c0cecb1c2f7579d21 |
| xgn1-part05.zip | 新概念一 | 72,045,298 | 68.7 MB | 0460b062702a79104ff5f173ccab1781433a9a369585082de3ceb4f565947b79 |
| xgn2-part01.zip | 新概念二 | 100,663,296 | 96.0 MB | 786815d0fe6e030ae192aa7ad1151281f2c4b2e44d7407c17560d68ff90dd942 |
| xgn2-part02.zip | 新概念二 | 100,663,296 | 96.0 MB | 45247c6b5fd4cdc20f6522aa18ab12cc596a70707972352dc01129e61b277649 |
| xgn2-part03.zip | 新概念二 | 100,663,296 | 96.0 MB | 09b59d2269f1e191e5810fa38a421d4f56b319f06e4980c380794be0093d599d |
| xgn2-part04.zip | 新概念二 | 100,663,296 | 96.0 MB | 1db8ccba95d7b20cf6c582dccbfe5c8234caf4193280174e0cb7b6c28913e0d3 |
| xgn2-part05.zip | 新概念二 | 100,663,296 | 96.0 MB | e6a128127db1f871fd6e1429736edf96613606e5974ce179973c236dd02bb75b |
| xgn2-part06.zip | 新概念二 | 100,663,296 | 96.0 MB | b1cda626b614790f522951e3f5ab75fda9e9d16ed1aaf01ca6cc19fefa551bfe |
| xgn2-part07.zip | 新概念二 | 66,474,474 | 63.4 MB | c45620b9fc4ede5c92810466c1ed7aa39405b89a646430c5c66a98de8f8e626b |
| xgn2old-part01.zip | 新概念二旧版 | 485,605 | 0.5 MB | b228ddd46f1721b9032732ef3a972a53d2dc58eafa93f189913b080ba5f4b75e |
| xgn3old-part01.zip | 新概念三旧版 | 84,283 | 0.1 MB | 09fe0c0e7e2e6d1f106ddef7844ffc66cc7e058f9148a6143c33e735ed6dc54a |

整包（拼接后）大小与 sha256：

| 套 | 整包 | 字节数 | sha256 |
|---|---|---|---|
| 新概念一 | 新概念一.zip | 474,698,482 | b84f77b9ebb8fef5864e12c0af022ba67351e84fb12d72398700f15da53cc12a |
| 新概念二 | 新概念二.zip | 670,454,250 | bc5e97c07b7c732a5e395efff00ab2a95d698ed6cff9b372a909a976188d4ce0 |
| 新概念二旧版 | 新概念二旧版.zip | 485,605 | b228ddd46f1721b9032732ef3a972a53d2dc58eafa93f189913b080ba5f4b75e |
| 新概念三旧版 | 新概念三旧版.zip | 84,283 | 09fe0c0e7e2e6d1f106ddef7844ffc66cc7e058f9148a6143c33e735ed6dc54a |

> 说明：附件按 96 MB 顺序切片分卷（ASCII 命名，规避 Release 对中文附件名的截断）。同一套 part01…partNN 按序号拼接即得整包 zip，再按上表整包 sha256 校验后解压。各分卷的 sha256 见第一节表格与仓库 `xgn/MANIFEST.json`。

## 二、还原方法

```
copy /b xgn1-part01.zip+xgn1-part02.zip+xgn1-part03.zip+xgn1-part04.zip+xgn1-part05.zip 新概念一.zip
copy /b xgn2-part01.zip+xgn2-part02.zip+xgn2-part03.zip+xgn2-part04.zip+xgn2-part05.zip+xgn2-part06.zip+xgn2-part07.zip 新概念二.zip
# Linux/macOS: cat xgn1-part0*.zip > 新概念一.zip
```

## 三、仓库内容（xgn/，共 20 个文件）

| 路径 | 大小 | 内容 |
|---|---|---|
| xgn/00-新概念抓取交付报告.md | 13,687 B | 完整交付报告（含「二次复核结论」一节） |
| xgn/00-视频清单汇总.csv | 538,912 B | 四册 1,609 条视频清单 / 108.71 GB |
| xgn/MANIFEST.json | 4,296 B | 四套的文件数、原始字节、整包 sha256、各分卷字节与 sha256、还原方式 |
| xgn/新概念一-清单.csv | 1,638,811 B | 本地路径 ↔ 源站路径 逐文件对照 |
| xgn/新概念一-缺口清单.csv | 20,998 B | 76+1 条缺口，含实测 URL 与 l1rss/vfs/ncp × 双UA 状态码 |
| xgn/新概念二-清单.csv | 1,049,195 B | 同上 |
| xgn/新概念二-缺口清单.csv | 44,056 B | 160 条（含 4 条已从 vfs 补回） |
| xgn/新概念二旧版-缺口清单.csv | 362 B | 1 条（第1课 1.5 文化点滴 无视频） |
| xgn/新概念三旧版-缺口清单.csv | 212 B | 无缺口说明 |
| xgn/scripts/x10_harvest.py | 18,605 B | 整册抓取脚本（幂等可重跑） |
| xgn/scripts/x20_video_lists.py | 6,377 B | 视频清单导出 |
| xgn/scripts/y10_verify.py ~ y17_final_stats.py（9 个） | 合计约 60 KB | 二次复核 / 多镜像复测 / 补抓 / 统计脚本 |
| xgn/scripts/y20_pack.py | 1,815 B | 打包分卷脚本 |

（`y21_github_upload.py` 含 PAT 被 GitHub secret scanning 拦下，未入库；上传脚本仅本地使用。）

## 四、回读校验结果（逐项实测）

| 校验项 | 方法 | 结果 |
|---|---|---|
| 附件数量 | `GET /releases/498090387/assets` | 14 / 14 ✅ |
| 文件名 | 附件列表 name 逐条比对 MANIFEST | 14 / 14 一致 ✅ |
| 字节数 | 附件列表 size 逐条比对 MANIFEST 分卷字节 | 14 / 14 一致 ✅ |
| 内容摘要 | GitHub 服务端 `digest`（sha256）与本地分卷 sha256 比对 | 14 / 14 一致 ✅ |
| 可访问性 | 每个附件 `Range: bytes=0-1023` 回读 | 14 / 14 返回 206 ✅ |
| 端到端抽检 | 完整下载 `xgn3old-part01.zip`（84,283 B）重算 sha256 | 与本地一致 ✅ |
| 仓库文件 | `GET /contents/xgn` 与 `/xgn/scripts` | 20 个文件全部在库 ✅ |

## 五、素材口径（同交付报告）

- 新概念一：110 个课程节点 / 108 课词库 3,152 词 / 72 课课文目录 / 260 篇正文 / 12,247 音频 / 1,062 图 / 72 提分练 / 91 抄默单（14,431 文件，449.3 MB）
- 新概念二（新版）：96 课 / 859 词 / 96 课课文目录 / 132 篇正文 / 7,518 音频 / 476 图 / 96 抄默单（9,080 文件，637.2 MB）
- 新概念二旧版：388 视频模块 / 775 条清单 / 64.67 GB（未下载）
- 新概念三旧版：60 视频模块 / 120 条清单 / 12.21 GB（未下载）
- 二次复核补回：新概念一 5 课目录 + 349 条教材例句；新概念二 4 课目录（仅 vfs 镜像有）+ 31 条资源。补后“源站可提供”范围内零缺口。
- 确认源站本身缺：新概念一 38 课无课文朗读模块 / 2 课无词库 / 36 课无提分练；新概念二 60 篇课文正文；新概念二旧版第 1 课 1.5 文化点滴无视频。

## 六、本地清理结果（第 3 步，2026-12-26）

前置条件（14/14 附件回读校验通过 + 本回执写好）满足后才执行。

- **删除**：23,510 个文件 / **3,429,905,582 字节（3,271.0 MB ≈ 3.19 GB）**
  - 素材目录 12 个：新概念一 `词库/课文/音频/图片/练习/其它应用`（14,421 文件 / 446.8 MB）、新概念二 同名 6 个目录（9,070 文件 / 635.1 MB）
  - 打包中间产物 19 个：`_pack\xgn*-part*.zip` 14 个分卷（1,078.2 MB）、`_pack\新概念*.zip` 4 个整包（1,092.7 MB）、`_speedtest.bin`（4.0 MB）
- **保留**（59 个文件 / 6.4 MB）：本回执、`00-新概念抓取交付报告.md`、`00-视频清单汇总.csv`、四套 `清单.csv` + `缺口清单.csv`（+ `_stat.json`/`_harvest.log`）、各套 `目录树\`（tree/csv/json）与 `视频清单\`、`_复核\` 22 个复核证据文件、`_xgn\` 全部脚本与样本 json、`_pack\MANIFEST.json` + 各校验 json/log
- 删除清单与剩余树：`_pack\_cleanup_plan.json`、`_pack\_cleanup_result.json`

素材完整副本只存在于本 Release 的 14 个分卷中，按第二节命令拼接还原。
