---
AIGC:
    Label: "1"
    ContentProducer: 001191440300708461136T1XGW3
    ProduceID: 44b815de896be78fc2b736fd36cebe18_5c8418c8f9eb11f1a94f525400de85a5
    ReservedCode1: JOiJyo1REspUGx9DpONB7glHB+AyqACeJhvwt9EMudWlo5njXxvuGOhh3JLtHRdTfTqXJzJE2DeZ+/YxHRvf5F8aI9fWFboSUdBoVzeudK+2EKmwquqe4mlGEDL1dqt+TySNOt+E/7mHWGq8F8FmVQb9HXMr/MrJSGq0XbHsXKkJ9salHwq7sqKc3/U=
    ContentPropagator: 001191440300708461136T1XGW3
    PropagateID: 44b815de896be78fc2b736fd36cebe18_5c8418c8f9eb11f1a94f525400de85a5
    ReservedCode2: JOiJyo1REspUGx9DpONB7glHB+AyqACeJhvwt9EMudWlo5njXxvuGOhh3JLtHRdTfTqXJzJE2DeZ+/YxHRvf5F8aI9fWFboSUdBoVzeudK+2EKmwquqe4mlGEDL1dqt+TySNOt+E/7mHWGq8F8FmVQb9HXMr/MrJSGq0XbHsXKkJ9salHwq7sqKc3/U=
---

# Netlify 部署说明（三语种站）

> 账号注册邮箱：`38028434@qq.com`（由站主本人持有，注册与邮箱验证需本人操作）
> 一个 Netlify 账号可建多个站点，不需要为每个语种开新账号。
> 仓库位置：`/home/debian/projects/novel-hub`

---

## 一、站点与构建参数

| 站点 | 语言 | Build command | Publish directory | 建议域名 |
|---|---|---|---|---|
| NovelCompass（英文） | en | `python3 build.py --lang en` | `dist/en` | novelcompass.com |
| NovelCompass BR（葡语） | pt | `python3 build.py --lang pt` | `dist/pt` | novelcompass.com.br |
| NovelCompass LATAM（西语） | es | `python3 build.py --lang es` | `dist/es` | novelcompass.mx |

- 生成器零依赖，不需要 `requirements.txt`，也不要用 `pip install`。
- 本地一次构建全部语种：`python3 build.py --lang all`（只构建 `config/` 下已存在的语种）。
- 每个语种需要两个文件：`config/<lang>.json`、`data/books.<lang>.json`。缺文件时不会构建该语种。

---

## 二、注册与首次部署（约 15 分钟）

1. 打开 https://app.netlify.com/signup ，用 `38028434@qq.com` 注册（GitHub 或邮箱均可）。
2. **查收验证邮件并点击确认**——这一步必须你本人完成，我无法代收验证码。
3. 把 `novel-hub` 推到 GitHub/Gitee 仓库（当前目录还不是 git 仓库，需要先 `git init` 并推远程）。
4. Netlify 控制台 → Add new site → Import an existing project → 选仓库。
5. 按下表填构建参数（以英文站为例）：

| 字段 | 值 |
|---|---|
| Branch to deploy | `main` |
| Build command | `python3 build.py --lang en` |
| Publish directory | `dist/en` |

6. Deploy。首次构建约 1 分钟，成功后拿到 `xxx.netlify.app` 临时域名。
7. 同一仓库再 Add new site 两次，分别把命令与目录换成 `pt / dist/pt`、`es / dist/es`。

---

## 三、绑定域名（DNS 可继续放 Cloudflare）

1. Netlify 站点 → Domain management → Add custom domain。
2. 在 DNS 服务商添加记录，**只用 DNS，不用 Cloudflare Pages**：
   - 根域 `novelcompass.com`：`A` 记录 → Netlify 提供的负载均衡 IP
   - `www`：`CNAME` → `<site>.netlify.app`
   - 子域方案（如 `br.novelcompass.com`）：`CNAME` → `<site>.netlify.app`
3. Netlify 自动签发 Let's Encrypt 证书，HTTPS 生效后再去 Search Console 提交 sitemap。

---

## 四、上线前必须替换的占位项（当前会阻止正确上线）

| 位置 | 当前值 | 必须改成 |
|---|---|---|
| `config/en.json` → `site_url` | `https://example.com` | 真实域名（影响 canonical、sitemap、OG） |
| `config/en.json` → `promo.goodnovel` | `REPLACE_WITH_GOODNOVEL_PROMO_LINK` | 任推邦渠道链接（未替换时 CTA 会输出 `#`） |
| `config/en.json` → `promo.novelmate` / `pinedrama` | 同上 | 对应渠道链接 |
| `config/en.json` → `contact_email` | `hello@example.com` | 可用邮箱 |
| `data/books.en.json` | 10 本**虚构占位书目** | 真实书目；虚构书名与评分不得上线 |

检查命令：

```bash
cd /home/debian/projects/novel-hub
grep -rn "REPLACE_WITH\|example.com" config/ && echo "仍有占位项，勿上线"
```

---

## 五、新增一个语种（约 30 分钟）

1. 复制 `config/en.json` → `config/pt.json`，改 `site_name`、`site_url`、`lang`、`promo`、`brand_accent`，并把 `ui` 段翻成目标语言。
2. 复制 `data/books.en.json` → `data/books.pt.json`，书名用平台官方译名，简介与推荐理由**重写**，不要机器直译。
3. 本地验证：`python3 build.py --lang pt`，检查 `dist/pt/index.html` 的 `<html lang>`、导航、CTA。
4. Netlify 新建站点，命令 `python3 build.py --lang pt`，目录 `dist/pt`。

`ui` 段所有键都可省略，省略时回退英文默认值；因此可以只翻关键页面，先上线再补全。

---

## 六、常见问题

| 现象 | 原因 | 处理 |
|---|---|---|
| 构建成功但页面是英文 | `config/pt.json` 缺 `ui` 翻译 | 补 `ui` 段 |
| CTA 点了不跳转 | `promo` 仍是 `REPLACE_WITH_...` | 换真实链接 |
| 构建报 `FileNotFoundError` | 缺 `config/<lang>.json` 或 `data/books.<lang>.json` | 补齐文件 |
| 中文/葡语乱码 | 文件编码不是 UTF-8 | 以 UTF-8 保存 |
| sitemap 里域名是 example.com | `site_url` 未改 | 改 `site_url` 后重新部署 |
*（内容由AI生成，仅供参考）*
