# 松鼠教育内容仓库 · 一册一分支

本仓库用于分发松鼠教育小学英语各册离线内容包。**每一册对应一个独立分支**，分支根目录只放该册的 `<册名>.zip`，因此每个分支的 tar.gz 下载体积约等于 zip 本身，不会把整仓内容打进一个包。

## 分支约定

- `main`：只放 `README.md`（本说明）、`manifest.json`（各册 zip 字节数与 SHA256）、`index.json`（各册词/短语数量），**不放任何 zip**。
- `<册名>` 分支（如 `3a`、`3b`、`4a`、`4b`、`5a`、`5b`、`6a`、`6b`）：orphan 分支，分支根目录**仅有一个文件** `<册名>.zip`，不含其他任何文件。
- 分支名与册名完全一致；下载时直接用分支名作为版本引用。

## 分支清单

| 分支名 | 根目录文件 | zip 字节数 | 说明 |
|---|---|---:|---|
| `3a` | `3a.zip` | 1085250 | 人教 PEP 3a |
| `3b` | `3b.zip` | 1184582 | 人教 PEP 3b |
| `4a` | `4a.zip` | 1195700 | 人教 PEP 4a |
| `4b` | `4b.zip` | 1218595 | 人教 PEP 4b |
| `5a` | `5a.zip` | 1309608 | 人教 PEP 5a |
| `5b` | `5b.zip` | 4589243 | 人教 PEP 5b |
| `6a` | `6a.zip` | 1503607 | 人教 PEP 6a |
| `6b` | `6b.zip` | 1892 | 占位空册（仅 volume.json，0 词 0 短语），保留分支保持册号连续，内容补齐后替换 |

各 zip 的 SHA256 见 `manifest.json`，下载后可自行比对。

## 下载方式

1. GitHub codeload（匿名直连，无需 token）：
   `https://codeload.github.com/songshu-edu/songshu-content/tar.gz/refs/heads/<分支名>`
2. jsDelivr CDN 直取单文件：
   `https://gcore.jsdelivr.net/gh/songshu-edu/songshu-content@<分支名>/<分支名>.zip`
3. 国内短链/镜像通道以实测报告为准；Gitee 镜像未建（需实名认证后另做）。

## 完整性说明

- 每个册分支的 tar.gz 解包后得到 `<册名>.zip`，其 SHA256 必须与 `manifest.json` 中记录一致。
- `6b` 当前为占位包，体积仅 1892 字节，不参与 1MB 口径测速。
