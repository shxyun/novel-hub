---
AIGC:
    Label: "1"
    ContentProducer: 001191440300708461136T1XGW3
    ProduceID: 44b815de896be78fc2b736fd36cebe18_3737f1fcf9ee11f1a94f525400de85a5
    ReservedCode1: ryOcvmG8ZWZflWadYuUcdDD13aAa8eIPJfCXiZ9WSjBe+iFnClkOk9WUcqmQXwRq8QlxYERLg3d65NL5QAM5EecS1j15kxpz9jvV8dNQVBe6iG012r14nvyhVlMPvNl58s8rfKE9mMfBBG4Grr4uGdSfMhEOfppSjcdCrvYFpoQSWB3t+z3n3a1GKDo=
    ContentPropagator: 001191440300708461136T1XGW3
    PropagateID: 44b815de896be78fc2b736fd36cebe18_3737f1fcf9ee11f1a94f525400de85a5
    ReservedCode2: ryOcvmG8ZWZflWadYuUcdDD13aAa8eIPJfCXiZ9WSjBe+iFnClkOk9WUcqmQXwRq8QlxYERLg3d65NL5QAM5EecS1j15kxpz9jvV8dNQVBe6iG012r14nvyhVlMPvNl58s8rfKE9mMfBBG4Grr4uGdSfMhEOfppSjcdCrvYFpoQSWB3t+z3n3a1GKDo=
---




# 部署方案：英文站 GitHub Pages，葡语/西语站 Netlify

> 仓库位置：`/home/debian/projects/novel-hub`（已初始化 git，分支 `main`，首次提交完成）
> 生成器零依赖，构建命令统一为 `python3 build.py --lang <lang>`，无需 `pip install`。
> Netlify 注册邮箱：`38028434@qq.com`（注册与邮箱验证需站主本人完成）

---

## 一、站点分配

| 站点 | 语言 | 平台 | 正式域名 | 发布目录 | 构建命令 |
|---|---|---|---|---|---|
| NovelCompass（英文） | en | GitHub Pages | `novel.shenlijun.cn` | `dist/en` | `python3 build.py --lang en` |
| NovelCompass BR（葡语） | pt | Netlify | `br.novel.shenlijun.cn` | `dist/pt` | `python3 build.py --lang pt` |
| NovelCompass LATAM（西语） | es | Netlify | `mx.novel.shenlijun.cn` | `dist/es` | `python3 build.py --lang es` |

- DNS 全部留在 Cloudflare，只加记录，不使用 Cloudflare Pages。
- 英文站用 GitHub Actions 构建（`.github/workflows/pages.yml` 已就位），`dist/` 已加入 `.gitignore`，仓库只存源码。
- `build.py` 会按 `config/<lang>.json` 里的 `cname` 字段自动生成 `CNAME` 文件，英文站已生成 `novel.shenlijun.cn`。

---

## 二、英文站部署到 GitHub Pages

### 1. 添加部署公钥（只需一次）

本机已有 SSH 密钥，公钥如下，需添加到 GitHub 账号 → Settings → SSH and GPG keys → New SSH key：

```
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIJPT5SRdNlKhCUwj2V7X0wn4YoteE2bi5WObaeCQw45i 83833467@qq.com
```

### 2. 新建仓库并推送

- GitHub 新建仓库 `novel-hub`，**必须 Public**（GitHub Pages 免费版不支持私有仓库），不要勾选初始化 README。
- 推送命令（把 `<用户名>` 换成你的 GitHub 用户名）：

```bash
cd /home/debian/projects/novel-hub
git remote add origin git@github.com:<用户名>/novel-hub.git
git push -u origin main
```

### 3. 开启 Pages

1. 仓库 → Settings → Pages → Build and deployment → Source 选 **GitHub Actions**。
2. 推送后 Actions 自动跑 `Deploy English site to GitHub Pages`，约 1 分钟完成，产物是 `dist/en`。
3. 首次部署成功后可访问 `https://<用户名>.github.io/novel-hub/`。

### 4. 绑定 custom domain

1. Settings → Pages → Custom domain 填 `novel.shenlijun.cn` → Save。
2. 等 DNS 生效后勾选 **Enforce HTTPS**（证书签发可能要几分钟到 1 小时）。
3. 仓库里 `dist/en/CNAME` 已由构建自动生成，无需手工维护。

---

## 三、Cloudflare DNS 记录

| 类型 | 名称 | 内容 | 代理状态 |
|---|---|---|---|
| CNAME | `novel` | `<用户名>.github.io` | **DNS only（灰云）** |
| CNAME | `br` | `<netlify站点名>.netlify.app` | 灰云 |
| CNAME | `mx` | `<netlify站点名>.netlify.app` | 灰云 |

- GitHub Pages 首次签发证书时务必灰云，否则验证可能失败；证书生效后可自行评估是否开橙云。
- `CNAME` 只适用于子域名，根域 `shenlijun.cn` 不动。

---

## 四、葡语/西语站部署到 Netlify

1. Netlify 用 `38028434@qq.com` 注册并完成邮箱验证（本人操作）。
2. Add new site → Import an existing project → 选同一个 `novel-hub` 仓库。
3. 构建设置：

| 字段 | 葡语站 | 西语站 |
|---|---|---|
| Branch | `main` | `main` |
| Build command | `python3 build.py --lang pt` | `python3 build.py --lang es` |
| Publish directory | `dist/pt` | `dist/es` |

4. 两个语种建两个站点，重复上述步骤。
5. 站点 → Domain management → Add custom domain，分别填 `br.novel.shenlijun.cn`、`mx.novel.shenlijun.cn`，再按第三节加 CNAME。
6. 前置条件：这两个语种的 `config/pt.json`、`data/books.pt.json`、`config/es.json`、`data/books.es.json` **目前还不存在**，需先建好内容再建站，否则构建会失败。

---

## 五、上线前必须替换的占位项

| 位置 | 当前值 | 必须改成 |
|---|---|---|
| `config/en.json` → `promo.goodnovel` | `REPLACE_WITH_GOODNOVEL_PROMO_LINK` | 任推邦渠道链接（未替换时 CTA 输出 `#`） |
| `config/en.json` → `promo.novelmate` / `pinedrama` | 同上 | 对应渠道链接 |
| `config/en.json` → `contact_email` | `hello@example.com` | 可用邮箱 |
| `data/books.en.json` | 10 本**虚构占位书目** | 真实书目；虚构书名与评分不得上线 |

`site_url` 已改为 `https://novel.shenlijun.cn`，canonical、OG、sitemap 均正确。

检查命令：

```bash
cd /home/debian/projects/novel-hub
grep -rn "REPLACE_WITH\|example.com" config/ && echo "仍有占位项，勿上线"
```

---

## 六、新增语种

1. 复制 `config/en.json` → `config/pt.json`，改 `site_name`、`site_url`、`cname`、`lang`、`promo`、`brand_accent`，并翻译 `ui` 段（可缺省，回退英文）。
2. 复制 `data/books.en.json` → `data/books.pt.json`，书名用平台官方译名，简介与推荐理由重写，不要机器直译。
3. 本地验证 `python3 build.py --lang pt`，检查 `<html lang>`、导航、CTA。
4. Netlify 新建站点，命令 `python3 build.py --lang pt`，目录 `dist/pt`。

---

## 七、常见问题

| 现象 | 原因 | 处理 |
|---|---|---|
| push 报 `Permission denied (publickey)` | 公钥未加到 GitHub | 按第二节第 1 步添加 |
| Actions 报 Pages 未启用 | Source 未选 GitHub Actions | Settings → Pages 里改 |
| 打开域名 404 | DNS 未生效或 custom domain 未保存 | 查 Cloudflare 记录、Pages 设置 |
| CTA 点了不跳转 | `promo` 仍是 `REPLACE_WITH_...` | 换真实链接 |
| 构建报 `FileNotFoundError` | 缺 `config/<lang>.json` 或 `data/books.<lang>.json` | 补齐文件 |
| sitemap 域名不对 | `site_url` 与 `cname` 不一致 | 改后重新构建部署 |

*（内容由AI生成，仅供参考）*
*（内容由AI生成，仅供参考）*
