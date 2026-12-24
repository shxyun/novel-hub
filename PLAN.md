# 多语子站规划（待定稿）

> 记录时间：2026-12-24
> 状态：**方案未定，暂停推进**；仅记录现状与待决项，不写代码、不建站、不改配置。
> 维护：Marvis。任何人不得据本文件擅自施工，需先由站主拍板。

## 1. 目标

在 `novel.shenlijun.cn`（英文站）之外，开葡语、西语两个子站，形成三语矩阵。
早期方案（2026-12-17）为：

| 语种 | 域名 | 原定平台 |
|---|---|---|
| 英文 en | `novel.shenlijun.cn` | GitHub Pages |
| 葡语 pt | `br.novel.shenlijun.cn` | Netlify |
| 西语 es | `mx.novel.shenlijun.cn` | Netlify |

## 2. 现状快照（2026-12-24）

| 项 | 状态 |
|---|---|
| `config/pt.json`、`config/es.json` | 存在，但 `promo` 仍是 `REPLACE_WITH_*`，邮箱为 example.com |
| `data/books.pt.json`、`data/books.es.json` | 存在，内容是**英文占位书目**（从 en 复制），不可上线 |
| `data/story.pt.json`、`data/story.es.json` | **不存在** |
| `build.py` | 已改为单故事生成器，只读 `config/<lang>.json` + `data/story.<lang>.json` |
| `.github/workflows/pages.yml` | 只构建并部署英文站（`dist/en`） |
| 结论 | pt/es 骨架当前**不可构建**，属空壳，需重建 |

## 3. 待决事项（拍板前不动手）

### 3.1 子站模式

- 方案 A：沿用「单本故事阅读 → 下载 App → App 内搜口令」，与英文站同一套生成器。
  - 优点：一套代码、三站一致、维护成本最低。
  - 代价：每个语种需要一本独立故事 + 独立口令。
- 方案 B：回到旧版「书单推荐」结构（多书、评分、榜单）。
  - 优点：内容体量大，适合长期 SEO。
  - 代价：需另写生成器，与英文站分裂，工作量翻倍。

### 3.2 部署平台

- 方案 A：三站统一 GitHub Pages（需为 pt/es 各建仓库或改 workflow 分目录发布）。
- 方案 B：英文 GitHub Pages，pt/es 走 Netlify（沿用 2026-12-17 原方案，需 Netlify 账号与构建配置）。

### 3.3 DNS

需确认 Cloudflare 是否已存在以下记录，未配置则上线后必然打不开：

| 类型 | 名称 | 目标 |
|---|---|---|
| CNAME | `br` | 待定（Netlify 站点名或 GitHub Pages） |
| CNAME | `mx` | 待定 |

### 3.4 内容来源

- 正文与书目：Trae 负责（翻译 / 改编 / 书目整理），格式对齐 `data/story.<lang>.json`。
- 口令：每种语言是否使用独立口令，需向推广后台申请后再定；不可复用英文口令冒充。

## 4. 前置依赖

1. 站主确认 3.1–3.4 四项。
2. 推广后台为 pt/es 各开推广码（如走独立口令）。
3. Trae 产出 `data/story.pt.json`、`data/story.es.json` 与对应封面。
4. DNS 记录就位。

## 5. 不阻塞事项

英文站 `novel.shenlijun.cn` 不依赖本规划，可独立上线与迭代。
*（内容由AI生成，仅供参考）*
