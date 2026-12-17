---
AIGC:
    Label: "1"
    ContentProducer: 001191440300708461136T1XGW3
    ProduceID: 44b815de896be78fc2b736fd36cebe18_791e875ef9d811f181d1525400cd780f
    ReservedCode1: DF4jPxVjDZiqMLBESija2u5ERkx9T23DYFy9mESfBZ/K5zHQ4gEp7pE5BM1qSge2Ny43T8DwpVSTspKiWNk17MgwqCZMxwekBhcWzzXatYLkD0lQovqE4DCsnyacHytT8VnTMzw54rHy5g/Fy2jQZYRJDLCU309TwhYQvWTqYSx7pP4n4edaIgMPc8U=
    ContentPropagator: 001191440300708461136T1XGW3
    PropagateID: 44b815de896be78fc2b736fd36cebe18_791e875ef9d811f181d1525400cd780f
    ReservedCode2: DF4jPxVjDZiqMLBESija2u5ERkx9T23DYFy9mESfBZ/K5zHQ4gEp7pE5BM1qSge2Ny43T8DwpVSTspKiWNk17MgwqCZMxwekBhcWzzXatYLkD0lQovqE4DCsnyacHytT8VnTMzw54rHy5g/Fy2jQZYRJDLCU309TwhYQvWTqYSx7pP4n4edaIgMPc8U=
---

# NovelCompass — 海外网文推荐站（骨架）

零依赖静态站，`build.py` 从 JSON 生成全站 HTML。目录即部署产物，可直接拖到 Netlify。

## 目录

```
novel-hub/
├── config/
│   └── en.json              # 站名、域名、推广链接、界面文案（必改）
├── data/
│   └── books.en.json        # 英文书目数据（唯一内容源）
├── build.py                 # 多语种生成器
├── DEPLOY.md                # Netlify 三站部署说明
└── dist/
    └── en/                  # 英文站产物（34 页）
```

## 当前生成内容（en）

| 页面 | 数量 | 用途 |
|---|---|---|
| 首页 | 1 | 榜单入口 + 分类 + 选书标准 |
| Best of 2026 | 1 | Top 10 榜单（ItemList 结构化数据） |
| 分类页 | 8 | romance / werewolf / billionaire / rebirth / paranormal / drama / fantasy / mystery |
| 单书页 | 10 | 简介 + 3 条推荐理由 + 阅读入口 + 相似推荐 |
| 长尾页 `novels-like-*` | 10 | 英文搜索主力，如 "novels like The Silent Vow" |
| 政策页 | 3 | about / disclosure / privacy（联盟审核必看） |

另含 `robots.txt`、`sitemap.xml`、`404.html`、`_headers`、`_redirects`。

## 使用

```bash
python3 build.py --lang en          # 只构建英文站 -> dist/en
python3 build.py --lang pt          # 葡语站 -> dist/pt（需 config/pt.json + data/books.pt.json）
python3 build.py --lang all         # 构建 config/ 下全部语种
python3 -m http.server -d dist/en 8000   # 本地预览 http://localhost:8000
```

界面文案集中在 `config/<lang>.json` 的 `ui` 段，缺省回退英文默认值，因此新语种可以先只翻关键页面。

## 上线前必须替换

1. `config/en.json` → `site_url` 改真实域名；`promo` 三条改成任推邦渠道链接（`sub=` 用于区分书目）。
2. `data/books.en.json` → 当前 10 本为**虚构占位数据**，必须换真实书目；虚构评分不要带上线。
3. `config/en.json` → `site_name` 改最终品牌名（`brand_accent` 控制品牌后缀高亮）。

## 部署（Netlify）

详见 `DEPLOY.md`。要点：一个账号建三个站点，构建命令 `python3 build.py --lang <lang>`，发布目录 `dist/<lang>`。

## 扩展方式

- 加书：往 `data/books.<lang>.json` 追加对象，`slug` 唯一，`similar` 填已存在的 slug，重跑构建。
- 加分类：新增 `genre` + `genre_label` 即可自动生成分类页。
- 加语种：新建 `config/<lang>.json` 与 `data/books.<lang>.json`，`ui` 段按需翻译，构建输出 `dist/<lang>/`。
*（内容由AI生成，仅供参考）*
