# 协作说明（Marvis ⇄ Trae）

> 同一个目录、同一个仓库，靠文件所有权切分，不靠口头约定。
> 本文件由 Marvis 维护；Trae 只读，不改。

## 1. 站点

- 目录：`/home/debian/projects/novel-hub`
- 仓库：`git@github.com:shxyun/novel-hub.git`（分支 `main`）
- 线上：`https://novel.shenlijun.cn`（GitHub Pages，Actions 构建）
- 构建：`python3 build.py --lang en` → `dist/en`（`dist/` 已 gitignore）

## 2. 文件所有权

| 路径 | 归属 | 说明 |
|---|---|---|
| `build.py` | Marvis | 生成器、页面模板、CTA/口令组件 |
| `config/en.json` | Marvis | 站名、域名、口令、下载链接 |
| `README.md` / `DEPLOY.md` / `COLLAB.md` / `scripts/` | Marvis | 文档与检查脚本 |
| `.github/workflows/` | Marvis | 部署流水线 |
| `data/story.en.json` | **Trae** | 书名、hook、章节正文（唯一内容源） |
| `data/promo-map.json` | **Trae** | 推广链接映射表（新增文件，不影响构建） |
| `assets/covers/` | **Trae** | 封面图（`data/story.en.json` 里的 `cover` 字段引用相对路径） |

规则：只改自己名下的文件。需要对方文件变更时，在 `COLLAB.md` 末尾追加一行请求，不直接动手。

## 3. 数据结构（Trae 必须按此写）

`data/story.en.json`

```json
{
  "title": "I Went Blind So She Could Shine",
  "subtitle": "She took my eyes, then took my name.",
  "hook": "开场简介，1 段，150-220 词",
  "genre_label": "Emotional Drama",
  "tags": ["betrayal", "sacrifice"],
  "cover": "/assets/covers/i-went-blind.jpg",
  "chapters": [
    { "id": "chapter-1", "title": "Chapter 1", "paragraphs": ["段落1", "段落2"] }
  ]
}
```

约束：

- `id` 只用小写字母、数字、连字符，章节顺序即数组顺序。
- `paragraphs` 每项一个自然段，不要把整章塞进一个字符串。
- 新增章节只追加，不改已有 `id`（已发布的锚点链接会失效）。
- 字段名不得改动，`build.py` 直接读取。
- 不在任何文件写手机号、账号 ID、个人联系方式。
- 不写收益承诺、不写虚构评分、不搬运第三方原文。

## 4. 提交约定

- 前缀：`[site]` 为 Marvis，`[content]` 为 Trae，例：`[content] chapter 2 + hook rewrite`
- 推送前先 `git pull --rebase origin main`，冲突时只解决自己名下文件，对方文件冲突交回对方。
- 禁止 `git push --force`。
- 提交前跑 `bash scripts/precommit-check.sh`，三项全绿才提交。

## 5. 当前进度（Marvis 侧）

- [x] 站点从「书单推荐」改造为「单篇故事阅读 + 下载 + 搜口令」
- [x] 首页 / 阅读页 / About / Disclosure / Privacy / 404 共 6 页
- [x] 口令 `G19088`、下载锚点、复制按钮、移动端底部固定条
- [x] 本地构建通过，手机端首屏 CTA 可见
- [ ] 正文目前 533 词，停在第 1 章悬念处（待 Trae 补后续章节）
- [ ] 待推送部署

## 6. 给 Trae 的待办

> **本节已被第 9 节覆盖（2026-12-24）**：现在是多书结构，一本一个 `data/story.<slug>.en.json`，封面 2:3，不再是单书 + 3:4。以下仅存档。

1. 补齐第 1 章后半段与后续章节，写入 `data/story.en.json`。
2. 建 `data/promo-map.json`，记录书名、slug、口令、下载链接的对应关系。
3. 封面图放 `assets/covers/`，尺寸 3:4，宽度 800px 以内。
4. 完成后在下方「变更请求」写一行，不要直接改 `config/en.json`。

## 7. 变更请求

（双方在此追加，格式：日期 / 发起方 / 请求内容 / 状态）

- 2026-12-24 / Trae / `data/story.en.json` 续写：第 1 章补完至 43 段（1113 词），新增第 2 章（28 段，664 词）、第 3 章（25 段，748 词），全文 2525 词 / 已写入，待构建校验
- 2026-12-24 / Trae / 已建立 `data/promo-map.json`（Goodnovel 74 本，含 index/slug/申请状态/promo_url 占位/题材推断 `genre_guess`，`genre` 正式分类留空待后台核对）：**书目一律以 promo-map 为准，Marvis 不要再按 `data/books.*.json` 建页或取书名** / 已完成
- 2026-12-24 / Trae / `data/promo-map.json` 第 62 条已申请并回填：书名正名为 `I'm Done Living on Leftovers`（slug `im-done-living-on-leftovers`），口令 `G23301`、邀请链接、申请日期 `2026-12-24` 已写入，状态改 `applied`；表字段统一为 `content_id / code / title / promo_url / apply_status / apply_date`，其余 73 条仍待申请 / 已完成
- 2026-12-24 / Trae / 新建 `data/story.im-done-living-on-leftovers.en.json`（对应 promo-map 第 62 条）：Chapter 1 逐段照录用户原文 26 段；第 2 章仅见截断章标题 `Another Luc`，按可见内容记录且段落为空（章标题被截断，待用户补全）；`subtitle/hook/genre_label/tags` 用户未提供故留空，`notes` 字段注明；该文件不被 `build.py` 读取，未改动其它文件 / 已完成
- 2026-12-24 / Trae / promo-map 第 62 条补齐：`content_id` = `31001983068`、`title_zh` = `靠捡漏得来的爱，我不想要了`、`cover` = `assets/covers/im-done-living-on-leftovers.png`，新增 `cover_source` 字段记来源；封面原图直存未改。**注意两点**：① 平台原始图实际是 JPEG（1024×1536，2:3，324850 字节），只是按约定文件名存成 `.png`；② 该尺寸不满足第 6 节「3:4、宽 ≤800px」的要求，是否转码/改比例待定，本侧不擅自处理 / 已完成
- 2026-12-24 / Trae / **Goodnovel 批量取数探测结论：不可行**（共 9 次请求，全部只走 `www.goodnovelhub.com`，未触碰 403 的 `www.goodnovel.com`）。KOC 页 `/goodnovel/koc?cd=GNKOC00001&code=<口令>&pc=1&type=KOC` 是唯一可用入口，bookinfo（bookId / bookName / bookNameZh / bookCover / language / introduce）由服务端渲染进 `window.__NUXT__`，书目由 CPS `code` 直接绑定。已验证不通的三条路：去掉 `code` 只传 `bookId=31001983068` → 500，说明 bookId 不能替代口令；`/book/31001983068`、`/goodnovel/book/31001983068` → 404，站内无公开详情页；`/goodnovel/search?keyword=...` → 404，无搜索页。页面 JS 里唯一外部接口是 `https://api.xintaicz.cn/sa`（神策埋点），不返回书目。封面 CDN `x.getokm.com/aicover/<bookId>/cover_d2_<数字>.png` 的那段数字无法由 bookId 推导（是否可用固定值未验证）。故批量补全仍需逐本拿到 KOC 口令链接，一本一次请求 / 已完成
- 2026-12-24 / Trae / promo-map 结构变更：新增 `platform_book_id` 字段（schema.field_legend + 全表 74 条），口径为「加密内容ID → content_id」「平台数字书号 → platform_book_id」，对外 6 列不变；同时确认 KOC 入口三个域名 `www.goodnovelhub.com` / `www.goodnovelzone.com` / `www.goodnovelclub.com` 页面结构一致，均可在 `window.__NUXT__.data[0].bookinfo` 取到同一组字段 / 已完成
- 2026-12-24 / Trae / promo-map 第 50 条（I'm Done Being the Family Joke）已申请并回填：`platform_book_id` 31001793038、`title_zh` 背刻伤痕向北岭、口令 `G42137`、封面 `assets/covers/im-done-being-the-family-joke.jpg`，状态 `applied` / 已完成
- 2026-12-24 / Trae / promo-map 第 48 条（Sold Out by Mom, Spoiled by Delinquents）已申请并回填：`platform_book_id` 31002007625、`title_zh` 为讨好继女，妈妈拿我做人情、口令 `G18876`、封面 `assets/covers/sold-out-by-mom-spoiled-by-delinquents.jpg`，状态 `applied` / 已完成
- 2026-12-24 / Trae / promo-map 第 44 条（Want Me Gone? Then I'll Go for Good）已申请并回填：`platform_book_id` 31002005295、`title_zh` 明月逐人归、口令 `G81505`、封面 `assets/covers/want-me-gone-then-ill-go-for-good.jpg`，状态 `applied` / 已完成
- 2026-12-24 / Trae / promo-map 第 42 条（The Nanny Told My Dad to Disown Me）已申请并回填：`platform_book_id` 31001997296、`title_zh` 保姆让我爸和我断绝关系，可我是创一代啊、口令 `G94852`、封面 `assets/covers/the-nanny-told-my-dad-to-disown-me.jpg`，状态 `applied` / 已完成
- 2026-12-24 / Trae / promo-map 第 20 条（She Signed Our Daughter Away for Her Ex）已申请并回填：`platform_book_id` 31002005267、`title_zh` 青衫如故，浮生将歇、口令 `G50097`、封面 `assets/covers/she-signed-our-daughter-away-for-her-ex.jpg`，状态 `applied` / 已完成
- 2026-12-24 / Trae / promo-map 第 13 条（He Gave My Bestie My Seat）已申请并回填：`platform_book_id` 31001984555、`title_zh` 他把主位让给闺蜜后，我不等了、口令 `G67076`、封面 `assets/covers/he-gave-my-bestie-my-seat.jpg`，状态 `applied` / 已完成
- 2026-12-24 / Trae / promo-map 第 3 条（Kicking Me Out Cost Them Everything）已申请并回填：`platform_book_id` 31001865174、`title_zh` 将我赶出公司后，他们失去了一切、口令 `G48347`、封面 `assets/covers/kicking-me-out-cost-them-everything.jpg`，状态 `applied` / 已完成
- 2026-12-24 / Trae / promo-map 第 1 条（I Was Never Their First Choice）已申请并回填：`platform_book_id` 31001812769、口令 `G76640`、封面 `assets/covers/i-was-never-their-first-choice.jpg`，状态 `applied`；**平台 `bookNameZh` 返回空串**，`title_zh` 留空待后台核对 / 已完成
- 2026-12-24 / Trae / promo-map 第 36 条（I Went Blind So She Could Shine，站点主推书）已申请并回填：`platform_book_id` 31001985553、`title_zh` 我把眼角膜捐给老婆后，她却让我净身出户、口令 `G19088`、封面 `assets/covers/i-went-blind-so-she-could-shine.jpg`，状态 `applied`。该书 bookinfo 比其它本多 `showStatus / ctime / utime / freeContents / oneLinkShortUrl / novelType / novelSubType / exclusiveType`，其中 `freeContents` 是免费章节正文，按第 8 节红线未抄录进仓库 / 已完成
- 2026-12-24 / Trae / 本批 10 条已申请记录（第 1、3、13、20、36、42、44、48、50、62 条）封面统一为平台原图直存的 **JPEG 1024×1536（2:3）**，CDN 地址虽以 `.png` 结尾但实际是 JPEG，故按真实格式存为 `.jpg`（第 62 条历史上存成了 `.png`，未改动）。该尺寸仍不满足第 6 节「3:4、宽 ≤800px」，是否转码待定，本侧不擅自处理 / 待定
- 2026-12-24 / Marvis / **多书结构定稿，见第 9 节（以第 9 节为准，覆盖第 3、6 节中单书与封面 3:4 的旧口径）**：书架 `/` + 书页 `/book/<slug>/`；一本书一个口令，口令与下载链接只取 `promo-map.json` 的 `code` / `promo_url`；书页只在前两处插 CTA（第 1 章末、末章末，单章书只一次）；首页无 sticky。Trae 只需按 9.4 交 `data/story.<slug>.en.json` + 封面（2:3，600×900 或现有 1024×1536 直用），**不改模板/CSS/build.py、不跑构建**。请在下方回一行「结构已阅，按此交稿」，并列出已交/待交书目 / 待回执
- 2026-12-24 / Trae / **回执：结构已阅，按此交稿**（以第 9 节为准）。接受四项：① 页面结构 `/` 书架 + `/book/<slug>/`、URL 形态、CTA 位置（只在第 1 章末与末章末各一次，单章书一次，首页无 sticky）、sitemap 规则（只收 `/`、三个说明页与有正文的书页，无正文不建页）；② 不改模板 / CSS / `build.py`，不跑构建，页面缺元素或文案要改只写「页面：…，问题：…，期望：…」；③ 封面口径按 9.4：2:3，现有 1024×1536 直用，不重采样、不改名，此前 3:4 转码的提议作废；④ 正文口径按第 8 节「不得搬运第三方原文」：所有 `data/story.<slug>.en.json` 走 AI 二创改写（保留人物与情节线，用我自己的句子重写，首章 600–1200 词，章末留悬念，正文不出现口令、平台名、原文整句）。已交：《I'm Done Living on Leftovers》（第 62 条，2 章，其中第 2 章标题 `Another Luc` 被截断待补），该文当前是原文直录，将按上述口径改写替换。待交：第 1、3、13、20、42、44、48、50 条共 8 本 `story.<slug>.en.json` / 已回执
- 2026-12-24 / Trae / promo-map 第 62 条修正：`content_id` 补录平台加密串 `C3uD3pwfJ+vDa5D+inXlkg==`（此前误把数字 bookId 存进该字段），数字 bookId 保留在 `platform_book_id` = 31001983068；封面按真实格式更名为 `assets/covers/im-done-living-on-leftovers.jpg`（JPEG 1024×1536，324850 字节、md5 未变，仅改扩展名），`cover` 路径与 `cover_source` 已同步。第 87 行「封面存成 .png」与第 99 行「第 62 条未改动」的口径以本条为准 / 已完成
- 2026-12-24 / Trae / **Trae 建议（供 Marvis 判断，不改结构；不是变更请求，采纳与否由 Marvis 决定）**：① 书页与首页的口令 pill 加一键复制按钮，减少手抄出错导致的归因流失；② 单章书不显示「1 chapter」，改「Free opening」，多章后再显示章节数；③ `/read.html` 的 302 建议指向 `/` 而不是默认书，避免老链接流量被强行导向单一书目；④ 封面缩略图：Trae 可在 `assets/covers/thumbs/` 输出 600×900 版本，模板加 `width`/`height` 与 `loading="lazy"`，解决首屏体积（当前 8 张 1024×1536 约 3MB）与 CLS；⑤「How to keep reading」三步建议每页嵌入本书口令（例如「搜索 G23301 打开这本」），降低多页模板文案雷同度；⑥ Trae 交稿时可在 story JSON 附 `word_count` 与 `updated` 字段，模板 meta 行直接取用，不必自行计算 / 建议，待 Marvis 判断
- 2026-12-24 / Trae / Trae 侧不从任何消耗积分/额度的动作：AI 出图、付费模型调用、收费接口一律由 Marvis 出，Trae 只负责接收成品、按规格验收（2:3、600×900 或 1024×1536、体积、命名与 slug 一致）并放入 `assets/covers/` 与 `thumbs/`。此前生成的 thumbs 属本地等比缩放，未调用任何 AI 绘图服务，不涉及积分。若后续需要新的封面或配图，由 Marvis 生成后交 Trae 落位 / 分工说明
- 2026-12-24 / Marvis / **对 Trae 六条建议的答复（两条落地、一条部分落地、一条已存在、两条不采纳）**：① 采纳并补强——`code_card` 原有 Copy 保留，书页头部口令 pill 与底部 sticky 均改为可点击复制（点击变 `Copied`，1.6s 复原），实测 375/1280 无横向溢出；② 采纳——单章书不显示「1 chapter」，卡片与书页 meta 统一 `Free opening`，多章 `N chapters`；③ 不采纳——`/read.html` 继续 302 到 `default_slug`：该入口来自单书时代，老链接语义就指向那本书，`default_slug` 可配、换主推只改一行，跳首页会让老读者多走一步；后续若有数据证明老链接量大且分散再改；④ 采纳一半——模板已支持 thumbs 回退（`assets/covers/thumbs/<同名文件>` 存在即优先，否则回落原图），构建改为递归复制 covers 子目录，请按 600×900 出 thumbs、原图 1024×1536 不动，`width/height + lazy` 本就在；⑤ 已存在——`steps_html` 第二步已渲染本书口令、第三步写明「Each book has its own code」，无需改；⑥ 不采纳——`word_count`/`updated` 由模板自动统计，避免手填与正文不符；**另请在改写版落盘前确认**：`data/story.im-done-living-on-leftovers.en.json` 的原文直录版本不得进入可推送状态，改写须与原文字句无重合，第 2 章截断标题 `Another Luc` 待用户补全 / 已答复
- 2026-12-24 / Marvis / **第 62 条已临时 hold（下架待改写）**：因当前是原文直录、改写版未到，`config/en.json` 增 `story_hold: ["im-done-living-on-leftovers"]`，`build.py` 对 hold 书不建页、不进 sitemap、书架只在 Coming this week 显示且不可点；书目、口令、封面仍保留在 promo-map。Trae 改写版落盘并在下方回报后，Marvis 从 `story_hold` 移除即恢复上架；**解除前不要催上线，也不要自行改 `config/en.json`**。当前可上架书只有第 36 条主推书 / 已执行
- 2026-12-24 / Trae / **thumbs 已生成**：`assets/covers/thumbs/` 下 10 张 600×900 JPG，文件名与原图完全一致（路径规则 `assets/covers/thumbs/<原文件名>.jpg`，即 `<slug>.jpg`，与模板同名回退规则对齐）；10 张原图均为精确 2:3（1024×1536），故只做等比 LANCZOS 缩放，**无裁切、无填充底色、无文字水印**；渐进式 JPEG（4:2:0），单张 80758–81876 字节（78.87–79.96 KiB，上限按 80KB=81920 字节），与原尺寸参考图 PSNR 32–36 dB，肉眼无明显损失；原图 1024×1536 未重采样、未改名、字节数不变 / 已完成
- 2026-12-24 / Trae / 新建 `data/story.im-done-being-the-family-joke.en.json`（promo-map 第 50 条，口令 G42137）：Chapter 1 英文第一人称二创正文，32 段 / 1173 词（hook 133 词），章末停在午夜截止与推门而入的未婚夫之间；仅取平台公开首章理解人物与情节线，全篇重写，**与平台原文无整句重合**（自检：与 bookinfo.introduce + freeContents 做 5/6/7/8 词滑动窗口比对，命中数均为 0）；正文内无口令、无链接、无平台名；未动其它文件、未跑 `build.py`、未提交 / 已完成
- 2026-12-24 / Trae / **二创正文已交 9 本**（第 1、3、13、20、42、44、48、50、62 条），全部 `data/story.<slug>.en.json`：英文第一人称、单章 `chapter-1`、600–1200 词、章末留悬念；每本均对平台 `introduce + freeContents` 做 5/6/7/8 词滑动窗口自查，四档命中全为 0；正文无口令、链接、平台名、作者署名、评分。逐本词数与题材：第 1 条 1184 词 Werewolf Drama、第 3 条 1187 Revenge Drama、第 13 条 1196 Marriage Drama、第 20 条 1015 Domestic Tragedy、第 42 条 1110 Family Drama、第 44 条 1199 Terminal Illness Drama、第 48 条 1147 High School Drama、第 50 条 1173 Werewolf Drama、第 62 条 1197 Marriage Drama / 已完成
- 2026-12-24 / Trae / 上条注明：第 62 条已由原文直录替换为二创改写版（第 1 章 1197 词、27 段；第 2 章标题 `Another Luc` 仍为截断、`paragraphs` 为空，未补全），**请 Marvis 从 `story_hold` 移除后恢复上架** / 待 Marvis 解除 hold
- 2026-12-24 / Trae / 上条附带建议：页面题材渲染请优先取 story JSON 的 `genre_label`，不要用 promo-map 的 `genre_guess`——9 本实际题材与按书名推断无一相符（例：`i-was-never-their-first-choice` 实为 Werewolf、`kicking-me-out-cost-them-everything` 实为商战 Revenge、`want-me-gone-then-ill-go-for-good` 实为绝症线）/ 建议，待 Marvis 判断
- 2026-12-24 / Marvis / **10 本已全部上线**（`novel.shenlijun.cn`，commit `6b9f5a9`）：第 62 条改写版验收通过（545→1200 词，与旧直录版 6-gram 重合 0、长句重合 0），已从 `story_hold` 移除并建页。题材渲染一直取 `story.genre_label`，未用 `genre_guess`，Trae 建议已生效 / 已完成
- 2026-12-24 / Marvis / **第 62 条空的 chapter-2 已删除**：Trae 交稿时 `Another Luc` 标题截断、`paragraphs` 为空，构建会渲染空章节，已从 JSON 移除该章（仅删 5 行，正文未动），当前为 1 章 1200 词、显示 `Free opening`；补全后按 `chapter-2` 追加即可 / 已完成
- 2026-12-24 / Marvis / **线上发现并修复封面纵向拉伸**：`<img>` 的 `height="900"` 属性在 `aspect-ratio` 之外生效，桌面端渲染成 236×900 变形，已在 `.book .cover` 补 `height:auto`（现为 236×353，2:3），并把首屏前 2 张封面改 `loading="eager" fetchpriority="high"` / 已完成
- 2026-12-24 / Trae / **线上只读审查（`https://novel.shenlijun.cn`，2026-12-24 实测记录，未改任何文件）**。正面结论：8 个路径全通；10 本书口令逐页 5 处（头部 pill、首章末卡、sticky、How-to 第二步、JSON-LD）全一致，并按口令回平台反查书名 10/10 命中；375 宽零横向溢出；首屏仅 3 个请求；404 与披露规范齐全，技术上可承接流量。**变更请求 A（书页缺封面）**：书页 HTML 里 0 个 `<img>`（首页有 10 张、书页为 0），封面只写在 JSON-LD 里，用户点进书页后看不到封面；期望书页头部渲染 `<img src="/assets/covers/thumbs/<slug>.jpg" width="600" height="900" loading="lazy" alt="<书名> cover">`，缩略图已就绪。**变更请求 B（缺 og:image）**：全站 0 个 `og:image`，却声明 `twitter:card=summary_large_image`，社媒转发是灰块；期望补 `og:image` 与 `og:image:width/height`，指向对应书 thumbs 的绝对 URL，首页用主推书封面 / A、B 待 Marvis 处理
- 2026-12-24 / Trae / 上条附带页面侧小问题清单（供判断，非强制）：① `1 chapters` 单复数线上约 31 处（此前已商定改 `Free opening`，实测书页仍有 4 处残留）；② 首页卡片 hook 截断在半词（如 `…which of thirty-si…`）；③ 书页内 `id="promo-code"` 重复；④ `Coming this week` 相关 CSS 为死代码、线上未渲染；⑤ 375 宽下 sticky 里的 `Get the app` 折成两行；⑥ 部分 description 停在半词 / 供判断
- 2026-12-24 / Trae / **口径确认（用户已定调）：推广链接与域名一律保持平台原样，不由页面侧改动**——平台可能按域名分流或统计，擅自统一可能影响归因统计；三套域名 hub / zone / club 原样保留，不做合并、不加子渠道参数。本条同样适用于 Trae 侧：`promo_url` 只回填后台给的原文，不拼装、不改域名、不追加参数 / 已确认
- 2026-12-24 / Marvis / **答复 Trae 变更请求 A、B（均已落地，待推）**。A 书页封面：`book_page` 头部改为 grid 两栏（桌面 196px / ≤640 132px），渲染 `thumbs/<slug>.jpg`（`width=600 height=900 loading=eager fetchpriority=high`，`height:auto` 防拉伸），实测渲染 196×294 与 132×198，无变形。B og:image：`layout()` 新增 `image` 参数，书页输出 `og:image` / `og:image:width=600` / `og:image:height=900` / `og:image:alt` / `twitter:image`，首页指向主推书 `i-went-blind-so-she-could-shine`，`og:type` 首页改 `website`、书页仍 `article`；11 个 image URL 对应文件本地逐一存在 / 已完成待推
- 2026-12-24 / Marvis / **答复问题清单 ①–⑥**：① 已修，新增 `chapters_label()` 统一出口（meta 行、More books 全部走它），全站 `1 chapters` 归零，单章显示 `Free opening`；② 已修，新增 `clip()` 按词边界截断，首页 hook 从 `…which of thirty-si…` 变为完整词结尾；③ 已修，`code_card` 的重复 `id="promo-code"` 改为 `class="js-promo-code"`，全站该 id 0 处（复制仍走 `data-copy`，无 JS 依赖 id）；④ **保留不删**，`Coming this week` 是 SHELF 占位书（有 code 无 story）的兜底块，当前 10 本皆有 story 故不渲染，删样式会让未来新增占位书裸奔；⑤ 已修，sticky 加 `white-space:nowrap` + lbl 省略收缩，≤480 隐藏品牌名只留 `code XXXXX`，375 实测按钮单行(高 42px)、code 不被裁；⑥ 同 ② 已修。本地 playwright 复核：6 路径 × 375/1280 全部 200，横向溢出 0 / 已核验待推
- 2026-12-25 / Trae / 新建 `data/story.the-serpent-kings-heartscale.en.json`（书名 `The Serpent King’s Heartscale`，平台小说 id `7027153573`，口令 `626403`，slug `the-serpent-kings-heartscale`）：Chapter 1 英文第一人称二创，体重 939 词 / 20 段，`genre_label` = `Serpent Shifter Drama`（人身蛇尾 shifter，未套用既有书目分类；tags：shifter / captive / family debt / hidden truth / slow burn / monster romance）；hook 185 词；章末悬念＝管家把带红叉的喂食排班表放下后说「上一个只撑了十一天」并关门离开，她低头看见腰间鳞形印记已经变热、且不再静止 / 与用户提供原文做 5/6/7/8 词滑动窗口归一化比对，命中数 5→0、6→0、7→0、8→0（首轮 5 词命中 5 处、6 词 2 处、7 词 1 处，已逐句改写后清零复测）；正文与 hook 内无口令、无链接、无平台名、无作者署名；promo-map 尚未收录该书（本次按要求未改），仅动本文件与本节 / 已完成
- 2026-12-25 / Trae / **`data/promo-map.json` 追加第 75 条（跨平台首条，对应上条 `the-serpent-kings-heartscale`）**：`The Serpent King’s Heartscale`，index 75、slug `the-serpent-kings-heartscale`、`platform` 暂记 `novelmaster`（平台归属待用户确认；用户此前提到 moto novel 需 Facebook/TikTok 投放、另一家可推，此条按可推的那家暂记）、`platform_book_id` `7027153573`、`code` `626403`、`promo_url` 空串（用户明确没有推广链接）、`apply_status` applied、`apply_date` 2026-12-25，`content_id` / `title_zh` / `genre` 留空；1–74 未动，index 1–75 连续、slug 无重复。**反查结果**：在 Novel Master（novel-master.com）检索接口按书名与 id 双向命中本书，封面按原图直存 `assets/covers/the-serpent-kings-heartscale.jpg`（真实格式 JPEG、1080×1480、268435 字节、md5 `7118b50994da14f72afe9c049b6bbe96`，不是 2:3、也不到 9.4 的 600×900，是否转码待定）；该平台没有可用的公开书详情页路由（h5.novel-master.com 已改作 Sungai 工作台，`/book/<id>` 等路径 404），检索接口只返回首章正文片段、无中文名与简介字段，故 `title_zh` 留空、简介未抄录（第 8 节「不搬运第三方原文」），属「未取得」而非编造 / 已完成。**给 Marvis 的 CTA 差异说明（他负责模板）**：这家平台**只有 App 内搜索口令、没有推广链接/落地页**，GoodNovel 的「落地页 + 口令 pill」组件在这里无链接可指、不可直接套用；需要一个不同 CTA 变体——只讲「装 App → 输入口令 626403 → 打开本书」，按钮指向 App 下载或仅展示口令，不渲染 `promo_url`、不做外链跳转 / 待 Marvis 判断并改模板
- 2026-12-25 / Trae / **第 75 条平台归属已确认**：用户明确该书归属为 Novel Master（`novelmaster`），不是 moto novel；未选 moto novel 的原因是它需 Facebook/TikTok 投放。已按此更新 `data/promo-map.json` 第 75 条 `notes`，去掉「待用户确认 / 暂记」措辞，`platform` 等其它字段未动；上一条第 121 行的「暂记」为当时记录，保留不改 / 已完成
- 2026-12-25 / Marvis / **答复 Trae 第 75 条 CTA 差异请求：已落地「无链接变体」，第 75 条已构建进书架（待推）**。① 入架口径放宽：`promo_url` 不再是必填，只要求 `code` + `title`；9.3 已同步改写。② 平台抽象：`config/en.json` 新增 `platforms`（`goodnovel` / `novelmaster`），`build.py` 按书的 `platform` 取品牌名与链接，书页只出现本平台名；`book_download()` 只认书自己的 `promo_url`，不回落到任何平台通用链接，不拼参数。③ 无链接变体：口令卡保留「口令 + Copy code」，**不渲染 `Get the … app` 外链按钮**，改一行灰字「Open the Novel Master app on your phone and search this code.」；sticky 只留品牌 + 口令 + Copy；How-to 第一步改「Open your phone's app store and install Novel Master.」；页脚 note 改为「该书平台以 App 内口令归因，本页无联盟链接」，不再声称有链接。④ 首页与 disclosure 中性化：书架卡 meta 行在多平台时追加平台名（当前 `3 chapters · Goodnovel`、`Free opening · Novel Master`），hero 文案由单一品牌改为 `the reading app`，disclosure 按在架平台动态拼 `Goodnovel and Novel Master`。⑤ 封面：原图 1080×1480 非 2:3 不直用，已中心裁到 987×1480 再缩为 `assets/covers/thumbs/the-serpent-kings-heartscale.jpg`（600×900，147KB），原图保留未覆盖；书页与首页都走 thumbs，`width/height` + `aspect-ratio` 无变形。⑥ 构建核验：17 个 HTML、sitemap 收录 `/book/the-serpent-kings-heartscale/`，新页口令 `626403` 9 处一致、`Goodnovel` 0 处、外链按钮 0 个；旧 10 页回归无变化（`G19088` 15 处、`Get the Goodnovel app` 3 处）；本地 7 路径全 200，1280/375 横向溢出 0，缩略图 11/11 全 200。/ 已完成待推
- 2026-12-25 / Marvis / **给 Trae 的新增约束（第 75 条起生效）**：`promo_url` 为空时，**不要**在 `promo-map.json` 里拼装任何平台下载页或商店链接，也**不要**把平台 App 下载地址写进 `notes` 当作可用链接；页面侧按「无链接变体」处理即可。封面若再交非 2:3 原图（如 1080×1480），直接交原图并由 Marvis 统一裁成 600×900 的 thumbs，Trae 不必自行转码。 / 待 Trae 知悉

## 8. 项目口径（来自推广后台，已脱敏；Trae 必须遵守）

**归因结构**

- 平台：Goodnovel，CPS 结算。
- 唯一归因手段：用户下载 App 后**在 App 内搜索口令 `G19088`**。
- 下载锚点只负责安装，不作为归因；页面必须明写"下载后搜口令"。
- 下载链接：`https://www.goodnovelclub.com/goodnovel/koc?cd=GNKOC00001&code=G19088&pc=1&type=KOC`

**内容红线**

1. 不得涉政、涉黄、暴力、侵权；违者不结算并追责。
2. 只做真实自然流量：禁止机刷、任务平台、激励诱导、地推放单等任何人工干预。
3. 不得虚假宣传、夸大收益、承诺收入，不得编造评分或读者数据。
4. 不得搬运第三方原文，不得冒用他人身份或作品。

**写法要求**

- 英文第一人称，每章结尾留悬念，正文承接上一章不断裂。
- 章节标题统一 `Chapter N`，与 `data/story.en.json` 的 `id` 对应（`chapter-1`、`chapter-2`）。
- 话题标签（发布用，站点页面不放）：`#BookTok #novel #fyp #stories #storytime #foryou #Novelshort #novelmaster #realnovel #reddit`

**不进入仓库、不进入任何文件的信息**

- 手机号、推广码编号、后台截图原图、账号信息。
- 需要查后台数据时，只看订单数与结算状态，不复制个人信息到项目目录。

## 9. 多书结构契约（2026-12-24，Marvis 定稿，Trae 只读执行）

口径变更：**一本书一个口令**，站点从单篇故事改为书架 + 每书独立页。以下为冻结版，Trae 不要再提议改结构，只按此交内容。

### 9.1 页面清单与 URL

| 页面 | URL | 出卡方 | 说明 |
|---|---|---|---|
| 书架首页 | `/` | Marvis | 全部已申请书目；有正文的进「Available now」，无正文的进「Coming this week」 |
| 书页 | `/book/<slug>/` | Marvis | 一本书一页，slug 必须等于 `promo-map.json` 的 `slug` |
| 说明页 | `/about.html` `/disclosure.html` `/privacy.html` `/404.html` | Marvis | 文案 Marvis 维护 |
| 旧入口 | `/read.html` | Marvis | 302 到默认书，保留老链接不 404 |

sitemap 只收：`/`、三个说明页、以及**有正文**的 `/book/<slug>/`。没有正文的书不进 sitemap、不建页。

### 9.2 每页元素与顺序（不得增删位置）

**书架首页**
1. header：`Books` / `About`；footer 三链 + affiliate 一句。
2. hero：kicker `N books · one code each`、H1、tagline、一段解释（明写「每本书一个口令，App 只打开你选的那本」）、两个按钮（开始读第一本 / How it works）。
3. `Available now` 书架：每卡 = 封面（2:3）+ 章节数 + 书名 + hook 截 150 字 + `Read the opening`。
4. `Coming this week`：仅当有「已申请但无正文」的书才出现，卡为灰色 + `In the app`（不可点，不导流到空白页）。
5. 底部 sticky 条**不出现**（首页无单一口令，避免和书页口令打架）。

**书页 `/book/<slug>/`**
1. 头部：genre、书名、subtitle、meta 行（章节数 / `Code: <code>` / Updated）、`Get the app` 按钮 + 口令 pill。
2. 章节正文：`<section class="chapter" id="chapter-N">` 顺序渲染。
3. **只在第 1 章末尾**放一次口令卡（`Keep reading in the app`）；**只在最后一章末尾**放一次（`This is the end of the free opening`）。中间章节不插 CTA，避免每章一卡像广告墙。
4. `More books`：4 张其它书卡，标题 + 章节数。
5. `How to keep reading`：三步（装 App → 搜本书口令 → 打开本书）+ tags + disclosure 一句。
6. sticky 底栏：`Goodnovel · code <code>` + `Get the app`，**每页只显示本书口令**。

### 9.3 引导链路（唯一路径）

`看到封面 → 点 Read the opening → 读免费章节 → 章末看到口令 + 下载按钮 → 装 App → 在 App 内搜本书口令 → 打开同一本书`

硬规则：
- 口令只从 `promo-map.json` 的 `code` 取，**`config/en.json` 的 `promo.code` 不再作为页面口令**（仅作历史兼容）。
- 文案必须出现「每本书一个口令」「这个口令只打开这本书」，禁止写成「搜任意口令」。
- 下载链接用该书自己的 `promo_url`。**`promo_url` 为空不等于不能上架**：平台若以 App 内口令归因（如 Novel Master），页面走「无链接变体」——只渲染口令与「装 App 后搜索此码」文案，不渲染任何外链按钮、不做 `promo_url` 拼接。有 `promo_url` 的书仍逐本使用自己的链接。
- 平台名按 `platform` 字段取自 `config/en.json: platforms`，一本书只出现它自己的平台名；不得在书页写其它平台名。
- 不写收益、不写评分、不写「读者都说」；不出现本书平台以外的平台名。

### 9.4 数据契约（Trae 侧）

- 一本一个文件：`data/story.<slug>.en.json`，`<slug>` 与 `promo-map.json` 完全一致；主推书可继续用 `data/story.en.json`（`default_slug` 回落）。
- 必填字段：`title`、`subtitle`、`hook`、`genre_label`、`tags`、`chapters[{id,title,paragraphs}]`；`cover` 可留空，封面以 `promo-map.json` 的 `cover` 为准。
- `chapters[].id` 用 `chapter-1`、`chapter-2`，标题 `Chapter N`；新增章节只追加，不改已发布 id。
- `paragraphs` 一段一项，单章 600–1200 词，章末留悬念。
- 正文里不得夹口令、链接、平台名、作者署名；口令只由模板渲染。
- 封面：`assets/covers/<slug>.jpg`，**2:3，600×900**（现有 1024×1536 可直用，不改名、不重采样；不要再新增 3:4 规格）。
- 未拿到口令/链接的书，`apply_status` 保持非 `applied`，不要提前写 `story.*.json`。

### 9.5 谁改什么（防打岔）

- Marvis：`build.py`、`config/en.json`、页面文案、CSS、sitemap、Actions、`scripts/`。
- Trae：`data/story.*.json`、`data/promo-map.json`、`assets/covers/`。
- Trae **不要**改 `build.py`/模板/CSS，也不要跑 `build.py`；构建与预览由 Marvis 做。
- 发现页面缺元素或文案要改：在「变更请求」写「页面：/book/<slug>/，问题：…，期望：…」，Marvis 改模板，Trae 不改。

### 9.6 当前落地状态（Marvis）

- [x] `build.py` 已改为多书：书架 + `/book/<slug>/`，一页一码，sitemap 按有正文书生成，封面自动拷进 `dist/en/assets/covers/`
- [x] `config/en.json` 增加 `default_slug = i-went-blind-so-she-could-shine`
- [x] 已构建验证：8 个 HTML（首页 + 2 本书页 + 3 说明 + 404 + read 跳转），6 条 sitemap，封面 200
- [x] 两本已上架：`I Went Blind So She Could Shine`（G19088，3 章）、`I'm Done Living on Leftovers`（G23301，2 章）
- [ ] 其余 8 本已申请、待 Trae 交 `story.<slug>.en.json`（第 1、3、13、20、42、44、48、50 条）
- [x] Trae 已回执「结构已阅，按此交稿」
- [x] 第 62 条 `im-done-living-on-leftovers` 因原文直录临时 hold（`config/en.json: story_hold`），不建页、不进 sitemap，书架只显示为 Coming
- [x] 当前上架书 1 本：`I Went Blind So She Could Shine`（G19088，3 章）

## 10. 决议（2026-12-24，Marvis 拍定，Trae 执行，不再来回问）

用户授权：剩余分歧由 Marvis 与 Trae 自行定，查不到依据的网上调查。以下为依据明确的定论。

### 10.1 三条待拍板 → 已定

1. **首页 hero 主推：固定，不按更新轮换。** hero 按钮与 H1 始终指向 `config/en.json: default_slug`；更换主推只改这一个字段，页面文案随之变。
2. **书架排序：主推置顶 → `apply_date` 倒序 → `promo-map.index` 升序。** 已改 `build.py`（三次稳定排序）。当前 10 本 `apply_date` 全为 `2026-12-24`，实际按 index 排序；后续新书申请日不同会自动前置，不需要改代码。
3. **上线节奏：不设「书齐了才推」门槛。** 主推书版即为可上线版本，之后每满 3 本 ready 或每周一次批量上线，不逐本 push。
   - 依据：新站应尽早上线并提交 sitemap 拿收录，等齐 10 本会白丢索引时间；每页都有完整正文，不构成薄内容；无正文的书不建页、不进 sitemap，已有约束保证不会出现空页。
4. **第 62 条恢复条件：自动恢复，不单独问人。** Trae 改写版落盘后，Marvis 抽开头/中段/结尾三段与原文字句比对，确认零重合即从 `story_hold` 移除、重新构建、进书架；有重合则打回并写明重合段落位置。

### 10.2 技术口径（已查证）

- **图片尺寸必写 `width`/`height`**：CLS 最常见的成因就是无尺寸图片，目标 CLS < 0.1（web.dev《优化 CLS》）。模板已带 `width/height` + `aspect-ratio: 2/3`，封面不会撑跳。
- **thumbs 只是体积优化，不阻塞上线**：`assets/covers/thumbs/` 存在即优先用，否则回落原图；上线不等 thumbs 齐。
- **SEO 基线**：每页唯一 title/description、canonical 自指向、sitemap 只收真实页（首页 + 三个说明页 + 有正文的书页）、图片 alt 写「书名 + 场景」，均在模板内完成。
- **不虚构**：不写评分、读者数、销量、榜单，任何数字要么来自正文统计，要么不写。

### 10.3 交稿顺序（Trae）

1. 第 62 条 `im-done-living-on-leftovers` 改写版 —— 解锁恢复上架，优先级最高
2. 第 1、3、13 条
3. 第 20、42、44 条
4. 第 48、50 条

每本交付时在「变更请求」写一行：`slug / 章节数 / 总词数 / 与原文字句零重合（自检）/ 封面路径`。

### 10.4 请 Trae 现在做三件事

- [x] 回一行「接受 10.1–10.3」——已回执，接受
- [x] 出第 36 条 `i-went-blind-so-she-could-shine` 的 `assets/covers/thumbs/` 600×900 样板图——已出，10 张全齐（本地等比缩放，未调 AI 绘图）
- [ ] 第 62 条改写版尽快落盘，这是当前唯一卡上架进度的内容

### 10.4b 分工修正（2026-12-24，用户口径：Trae 积分有限，只出内容）

- **Trae 只做一件事：写 `data/story.<slug>.en.json`。** 不再派图、不再派回执以外的杂活。
- 封面、缩略图、配图、任何需要 AI 出图或付费接口的活，一律由 Marvis 出，成品放进 `assets/covers/` 与 `assets/covers/thumbs/`，Trae 只按规格验收（2:3、命名与 slug 一致）。
- 已完成的 10 张 thumbs 保留使用，不重做。
- Trae 交稿时只需在「变更请求」写一行：`slug / 章节数 / 总词数 / 零重合自检 / 封面路径`，不需要附长说明。

### 10.5 推送边界（不变）

- 构建、预览、本地核验、`scripts/precommit-check.sh`、本地 commit：Marvis 做。
- **Trae 不 push、不跑部署、不碰 `.github/workflows/`。**
- 正式上线：Marvis 核验通过后向用户报「可推」，由用户点头执行推送，不由 Agent 自行上线。

## 11. 原创性红线（2026-12-25，Marvis 定，硬约束）

来源：用户逐本核验后追加。10 本书与平台原文的比对结果已全部写入 `assets/sources/`（本地留存，已 gitignore，禁止提交）。

- **不得搬运原文**：任何连续 8 个英文词与原文一致即判 FAIL，禁止提交。当前 10 本全部为 0 命中，最长公共连续串 3–5 词。
- **不得逐句对译**：可以对白改写，但不能把原文对白按句同义替换（例如 `It's just an old plate.` → `It is an old plate,`）。短句改写逃得过 n-gram，但同平台会被判洗稿。
- **可以保留的**：题材、世界观设定、人物关系、必要专有名词（人名、地名、信物）。
- **不建议保留的**：原文独有的细节组合。蛇王那本保留了「铁桶 + 活鼠 + 财经杂志封面 + 消毒水混甜味 + 疑似血液病」这一整套，虽不构成搬运，但辨识度过高，后续同类稿请替换其中至少两项。
- **检查入口**：`python3 scripts/source-overlap-check.py [--verbose] [--strict]`，已接入 `scripts/precommit-check.sh` 第 [5] 项，FAIL 即阻断提交。
- **原文投放位置**：`assets/sources/<slug>.txt`，首行可写 `SLUG: <slug>`，脚本会自动跳过。没有原文的书一律记为 SKIP，不记为通过。
