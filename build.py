#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NovelCompass static site generator.
Zero dependencies.

Run:
    python3 build.py                # 默认英文站 -> dist/en
    python3 build.py --lang pt      # 葡语站   -> dist/pt
    python3 build.py --lang es      # 西语站   -> dist/es
    python3 build.py --lang all     # 构建 config/ 下全部语种

每个语种需要：
    config/<lang>.json        站名、域名、推广链接、界面文案
    data/books.<lang>.json    该语种的书目内容
"""
import json
import html
import sys
import shutil
from pathlib import Path
from datetime import date

BASE = Path(__file__).resolve().parent


def _arg(flag, default=None):
    if flag in sys.argv:
        i = sys.argv.index(flag)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default


LANG = _arg("--lang", "en")

DEFAULT_UI = {
    "nav_best": "Best of {year}",
    "nav_genres": "Genres",
    "nav_about": "About",
    "footer_note": "Some links are affiliate links.",
    "footer_about": "About",
    "footer_disclosure": "Disclosure",
    "footer_privacy": "Privacy",
    "updated": "Updated {date}",
    "hero_h1": "Find your next obsession<br>in 60 seconds.",
    "hero_p": "Hand-picked web novels that respect your time. Real opinions, clear reasons, no spoilers.",
    "hero_cta1": "See the top 10",
    "hero_cta2": "Browse by genre",
    "picks_h2": "Editor's picks",
    "picks_sub": "Six books we would recommend without hesitating.",
    "genres_h2": "Browse by genre",
    "genres_sub": "Pick a mood, not a category.",
    "how_h2": "How we pick",
    "how_p1": "We read the first 30 chapters, then the last 10. If a book only works because of a cliffhanger, it does not make the list. If the heroine loses her agency halfway through, it does not make the list either.",
    "how_p2": "Every recommendation includes three concrete reasons. If we cannot name three, we do not publish it.",
    "aff_note": "Some links on this site are affiliate links. If you start reading through them, we may earn a commission at no extra cost to you.",
    "best_h1": "The 10 best web novels right now",
    "best_p": "Ranked by pacing, character agency and ending quality — not by how many ads we can put on the page.",
    "best_tag": "{year} ranking",
    "chapters": "chapters",
    "genre_tag": "Genre",
    "genre_p": "{n} hand-picked titles in this genre. No filler, no 500-chapter doorstops we would not finish ourselves.",
    "why_h2": "Why it is worth your night",
    "skip_h2": "Who should skip it",
    "skip_p": "If you want non-stop action from page one, this is a slow build. Give it ten chapters; if the voice has not grabbed you by then, it probably will not.",
    "cta_h3": "Read {title}",
    "cta_p": "Opens on the platform that hosts the full novel. Free chapters available.",
    "cta_btn": "Start reading",
    "tags_h2": "Tags",
    "disclosure_note": "Affiliate disclosure: we may earn a commission if you start reading through the link above, at no extra cost to you.",
    "similar_h2": "If you liked this",
    "similar_sub": "Three more books with the same energy.",
    "likes_tag": "Reading guide",
    "likes_h1": "10 novels like {title}",
    "likes_p": "Same mood, same tension, none of them a copy. Start with the first three if you want the closest match.",
    "likes_unsure_h3": "Still not sure?",
    "likes_unsure_p": "Read the full review of {title} first — it explains exactly what makes it work.",
    "likes_unsure_btn": "Read the review",
    "about_title": "About {site}",
    "about_p": [
        "{site} is a small editorial site about web novels and short dramas. We read the books we recommend, and we say why.",
        "We do not publish sponsored rankings. Affiliate links are disclosed on every page where they appear.",
        "If you want a title considered, email us. We answer every serious pitch.",
    ],
    "disclosure_title": "Affiliate Disclosure",
    "disclosure_p": [
        "Some links on this site are affiliate links. If you click one and start reading or subscribe, we may earn a commission. The price you pay does not change.",
        "We only link to platforms we have used. A commission never decides whether a book makes a list.",
    ],
    "privacy_title": "Privacy Policy",
    "privacy_p": [
        "We use privacy-friendly analytics to count page views. We do not sell personal data.",
        "Third-party platforms you visit through our links have their own privacy policies.",
    ],
    "notfound_title": "Page not found",
    "notfound_p": "The page you requested does not exist.",
    "notfound_btn": "Back to home",
    "home_title": "{site} — Web novels worth your night",
    "best_title": "The 10 Best Web Novels ({year}) — {site}",
    "best_desc": "Our ranked list of the best web novels right now, with three concrete reasons for each pick.",
    "genre_title": "Best {label} Novels — {site}",
    "genre_desc": "Hand-picked {label} web novels with reasons to read each one.",
    "book_title": "{title} — Review & Where to Read — {site}",
    "likes_title": "10 Novels Like {title} — {site}",
    "likes_desc": "Looking for books similar to {title}? Here are hand-picked alternatives with the same mood and pacing.",
    "itemlist_name": "Best web novels",
}


def load_lang(lang):
    """载入某语种的配置与书目，返回 (cfg, books)。"""
    cfg_path = BASE / "config" / f"{lang}.json"
    if not cfg_path.exists():
        cfg_path = BASE / "config.json"          # 兼容旧结构
    books_path = BASE / "data" / f"books.{lang}.json"
    if not books_path.exists():
        books_path = BASE / "data" / "books.json"
    missing = [str(p.relative_to(BASE)) for p in (cfg_path, books_path) if not p.exists()]
    if missing:
        raise SystemExit(f"[{lang}] 缺少必要的文件：{', '.join(missing)}\n"
                         f"请先创建 config/{lang}.json 与 data/books.{lang}.json")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    books = json.loads(books_path.read_text(encoding="utf-8"))["books"]
    ui = dict(DEFAULT_UI)
    ui.update(cfg.get("ui", {}))
    cfg["_ui"] = ui
    return cfg, books


def activate(lang):
    """把某语种的配置注入模块级全局。"""
    global CFG, BOOKS, OUT, SITE, SITE_NAME, GENRES, UI
    CFG, BOOKS = load_lang(lang)
    UI = CFG["_ui"]
    SITE = CFG["site_url"].rstrip("/")
    SITE_NAME = CFG["site_name"]
    OUT = BASE / "dist" / lang
    GENRES = {}
    for b in BOOKS:
        GENRES.setdefault(b["genre"], {"label": b["genre_label"], "books": []})["books"].append(b)


TODAY = date.today().isoformat()
YEAR = date.today().year


def tr(key, **kw):
    """取界面文案并填充占位符。"""
    s = UI.get(key, key)
    return s.format(year=YEAR, date=TODAY, site=SITE_NAME, **kw) if isinstance(s, str) else s

CSS = """
:root{--ink:#14161a;--muted:#5f6672;--line:#e6e8ec;--bg:#fbfaf8;--card:#fff;--accent:#b4392f;--accent-2:#8c2a22}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 -apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
a{color:inherit;text-decoration:none}
.wrap{max-width:1060px;margin:0 auto;padding:0 22px}
header.site{border-bottom:1px solid var(--line);background:rgba(251,250,248,.9);position:sticky;top:0;backdrop-filter:blur(8px);z-index:9}
header.site .wrap{display:flex;align-items:center;justify-content:space-between;height:64px}
.brand{font-family:Georgia,"Times New Roman",serif;font-size:22px;letter-spacing:.2px}
.brand span{color:var(--accent)}
nav a{margin-left:22px;font-size:14px;color:var(--muted)}
nav a:hover{color:var(--ink)}
.hero{padding:64px 0 40px;border-bottom:1px solid var(--line)}
.hero h1{font-family:Georgia,serif;font-size:44px;line-height:1.15;margin:0 0 14px;letter-spacing:-.5px}
.hero p{font-size:18px;color:var(--muted);max-width:620px;margin:0}
.section{padding:44px 0}
.section h2{font-family:Georgia,serif;font-size:28px;margin:0 0 6px}
.section .sub{color:var(--muted);margin:0 0 26px;font-size:15px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:22px;transition:.18s}
.card:hover{transform:translateY(-2px);box-shadow:0 8px 24px rgba(20,22,26,.06)}
.card .tag{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);font-weight:600}
.card h3{font-family:Georgia,serif;font-size:21px;margin:8px 0 8px}
.card p{color:var(--muted);font-size:15px;margin:0 0 14px}
.meta{font-size:13px;color:var(--muted);display:flex;gap:14px}
.btn{display:inline-block;background:var(--accent);color:#fff;padding:11px 20px;border-radius:7px;font-size:15px;font-weight:600}
.btn:hover{background:var(--accent-2)}
.btn.ghost{background:transparent;color:var(--accent);border:1px solid var(--accent)}
.hero-cta{margin-top:26px;display:flex;gap:12px;flex-wrap:wrap}
.book-head{padding:48px 0 28px;border-bottom:1px solid var(--line)}
.book-head h1{font-family:Georgia,serif;font-size:40px;margin:6px 0 10px}
.reasons{list-style:none;padding:0;margin:0}
.reasons li{padding:14px 0;border-bottom:1px solid var(--line);display:flex;gap:12px}
.reasons li:last-child{border:0}
.reasons b{color:var(--accent)}
.prose{max-width:720px}
.prose h2{font-family:Georgia,serif;font-size:26px;margin:36px 0 12px}
.prose p{color:#2c3038;margin:0 0 16px}
.cta-box{background:#fff;border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:8px;padding:24px;margin:34px 0}
.cta-box h3{font-family:Georgia,serif;margin:0 0 8px;font-size:20px}
.cta-box p{color:var(--muted);margin:0 0 16px;font-size:14px}
.footer{border-top:1px solid var(--line);margin-top:50px;padding:34px 0;color:var(--muted);font-size:13px}
.footer .wrap{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap}
.footer a{margin-right:14px}
.pill{display:inline-block;font-size:12px;color:var(--muted);border:1px solid var(--line);border-radius:99px;padding:3px 10px;margin:0 6px 6px 0}
.note{font-size:12px;color:var(--muted);border-top:1px dashed var(--line);padding-top:12px;margin-top:26px}
@media(max-width:640px){.hero h1{font-size:32px}.hero{padding:40px 0 28px}.book-head h1{font-size:30px}nav a{margin-left:12px}}
"""


def esc(s):
    return html.escape(str(s), quote=True)


def promo(slug):
    base = CFG["promo"]["goodnovel"]
    if base.startswith("REPLACE"):
        return "#"
    sep = "&" if "?" in base else "?"
    return f"{base}{sep}sub={slug}"


def brand_html():
    """站名中高亮品牌后缀（可在 config 里用 brand_accent 指定）。"""
    accent = CFG.get("brand_accent", "Compass")
    if accent and accent in SITE_NAME and len(accent) < len(SITE_NAME):
        return esc(SITE_NAME).replace(esc(accent), f"<span>{esc(accent)}</span>", 1)
    return esc(SITE_NAME)


def layout(title, desc, path, body, jsonld=None, noindex=False):
    canonical = SITE + path
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    return f"""<!doctype html>
<html lang="{CFG['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
{robots}
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:site_name" content="{esc(SITE_NAME)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='18' fill='%23b4392f'/><text x='50' y='68' font-size='54' text-anchor='middle' fill='white' font-family='Georgia'>N</text></svg>">
<style>{CSS}</style>
{ld}
</head>
<body>
<header class="site"><div class="wrap">
<a class="brand" href="/">{brand_html()}</a>
<nav><a href="/best.html">{tr('nav_best')}</a><a href="/#genres">{tr('nav_genres')}</a><a href="/about.html">{tr('nav_about')}</a></nav>
</div></header>
{body}
<footer class="footer"><div class="wrap">
<div>© {YEAR} {esc(SITE_NAME)}. {tr('footer_note')}</div>
<div><a href="/about.html">{tr('footer_about')}</a><a href="/disclosure.html">{tr('footer_disclosure')}</a><a href="/privacy.html">{tr('footer_privacy')}</a></div>
</div></footer>
</body></html>"""


def book_card(b):
    return f"""<a class="card" href="/book/{esc(b['slug'])}.html">
<div class="tag">{esc(b['genre_label'])}</div>
<h3>{esc(b['title'])}</h3>
<p>{esc(b['hook'])}</p>
<div class="meta"><span>★ {b['rating']}</span><span>{b['chapters']} chapters</span></div>
</a>"""


def index_page():
    top = sorted(BOOKS, key=lambda x: -x["rating"])[:6]
    genre_html = "".join(
        f'<a class="pill" href="/genre/{esc(g)}.html">{esc(v["label"])} ({len(v["books"])})</a>'
        for g, v in sorted(GENRES.items(), key=lambda kv: kv[1]["label"])
    )
    body = f"""
<section class="hero"><div class="wrap">
<div class="tag" style="color:var(--accent);font-size:12px;letter-spacing:.1em;text-transform:uppercase;font-weight:600">{tr('updated')}</div>
<h1>{tr('hero_h1')}</h1>
<p>{tr('hero_p')}</p>
<div class="hero-cta"><a class="btn" href="/best.html">{tr('hero_cta1')}</a><a class="btn ghost" href="#genres">{tr('hero_cta2')}</a></div>
</div></section>

<section class="section"><div class="wrap">
<h2>{tr('picks_h2')}</h2><p class="sub">{tr('picks_sub')}</p>
<div class="grid">{''.join(book_card(b) for b in top)}</div>
</div></section>

<section class="section" id="genres"><div class="wrap">
<h2>{tr('genres_h2')}</h2><p class="sub">{tr('genres_sub')}</p>
{genre_html}
</div></section>

<section class="section"><div class="wrap prose">
<h2>{tr('how_h2')}</h2>
<p>{tr('how_p1')}</p>
<p>{tr('how_p2')}</p>
<div class="note">{tr('aff_note')} <a href="/disclosure.html">{tr('footer_disclosure')}</a>.</div>
</div></section>
"""
    return layout(
        tr("home_title"),
        CFG["description"],
        "/",
        body,
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": SITE_NAME,
            "url": SITE,
            "potentialAction": {
                "@type": "SearchAction",
                "target": SITE + "/best.html?q={search_term_string}",
                "query-input": "required name=search_term_string",
            },
        },
    )


def best_page():
    ranked = sorted(BOOKS, key=lambda x: -x["rating"])
    items = "".join(
        f"""<div class="card"><div class="tag">#{i} · {esc(b['genre_label'])}</div>
<h3><a href="/book/{esc(b['slug'])}.html">{esc(b['title'])}</a></h3>
<p>{esc(b['hook'])}</p><div class="meta"><span>★ {b['rating']}</span><span>{b['chapters']} {tr('chapters')}</span></div></div>"""
        for i, b in enumerate(ranked, 1)
    )
    body = f"""<section class="book-head"><div class="wrap">
<div class="tag">{tr('best_tag')}</div><h1>{tr('best_h1')}</h1>
<p style="color:var(--muted);max-width:640px">{tr('best_p')}</p>
</div></section>
<section class="section"><div class="wrap"><div class="grid">{items}</div></div></section>"""
    jsonld = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": tr("itemlist_name"),
        "itemListElement": [
            {"@type": "ListItem", "position": i, "url": f"{SITE}/book/{b['slug']}.html", "name": b["title"]}
            for i, b in enumerate(ranked, 1)
        ],
    }
    return layout(tr("best_title"),
                  tr("best_desc"),
                  "/best.html", body, jsonld)


def genre_page(g, v):
    body = f"""<section class="book-head"><div class="wrap">
<div class="tag">{tr('genre_tag')}</div><h1>{esc(v['label'])}</h1>
<p style="color:var(--muted);max-width:620px">{tr('genre_p', n=len(v['books']))}</p>
</div></section>
<section class="section"><div class="wrap"><div class="grid">{''.join(book_card(b) for b in sorted(v['books'], key=lambda x: -x['rating']))}</div></div></section>"""
    return layout(tr("genre_title", label=v["label"]),
                  tr("genre_desc", label=v["label"].lower()),
                  f"/genre/{g}.html", body)


def book_page(b):
    similar = [x for x in BOOKS if x["slug"] in b["similar"]][:3]
    reasons = "".join(f"<li><b>→</b><div>{esc(r)}</div></li>" for r in b["why"])
    tags = "".join(f'<span class="pill">{esc(t)}</span>' for t in b["tags"])
    body = f"""<section class="book-head"><div class="wrap">
<div class="tag">{esc(b['genre_label'])}</div>
<h1>{esc(b['title'])}</h1>
<p style="color:var(--muted);max-width:680px;font-size:18px">{esc(b['hook'])}</p>
<div class="meta" style="margin-top:14px"><span>★ {b['rating']}</span><span>{b['chapters']} {tr('chapters')}</span><span>by {esc(b['author'])}</span></div>
</div></section>

<section class="section"><div class="wrap prose">
<p>{esc(b['blurb'])}</p>
<h2>{tr('why_h2')}</h2>
<ul class="reasons">{reasons}</ul>
<h2>{tr('skip_h2')}</h2>
<p>{tr('skip_p')}</p>
<div class="cta-box">
<h3>{tr('cta_h3', title=esc(b['title']))}</h3>
<p>{tr('cta_p')}</p>
<a class="btn" href="{esc(promo(b['slug']))}" rel="sponsored nofollow noopener" target="_blank">{tr('cta_btn')}</a>
</div>
<h2>{tr('tags_h2')}</h2><div>{tags}</div>
<div class="note">{tr('disclosure_note')}</div>
</div></section>

<section class="section"><div class="wrap">
<h2>{tr('similar_h2')}</h2><p class="sub">{tr('similar_sub')}</p>
<div class="grid">{''.join(book_card(x) for x in similar)}</div>
</div></section>"""
    jsonld = {
        "@context": "https://schema.org",
        "@type": "Book",
        "name": b["title"],
        "author": {"@type": "Person", "name": b["author"]},
        "genre": b["genre_label"],
        "description": b["blurb"],
        "url": f"{SITE}/book/{b['slug']}.html",
    }
    return layout(tr("book_title", title=b["title"]),
                  b["hook"], f"/book/{b['slug']}.html", body, jsonld)


def like_page(b):
    picks = [x for x in BOOKS if x["slug"] in b["similar"]]
    body = f"""<section class="book-head"><div class="wrap">
<div class="tag">{tr('likes_tag')}</div>
<h1>{tr('likes_h1', title=esc(b['title']))}</h1>
<p style="color:var(--muted);max-width:660px">{tr('likes_p')}</p>
</div></section>
<section class="section"><div class="wrap"><div class="grid">{''.join(book_card(x) for x in picks)}</div>
<div class="cta-box"><h3>{tr('likes_unsure_h3')}</h3><p>{tr('likes_unsure_p', title=esc(b['title']))}</p>
<a class="btn ghost" href="/book/{esc(b['slug'])}.html">{tr('likes_unsure_btn')}</a></div>
</div></section>"""
    return layout(tr("likes_title", title=b["title"]),
                  tr("likes_desc", title=b["title"]),
                  f"/novels-like-{b['slug']}.html", body)


def static_page(slug, title, paragraphs):
    ps = "".join(f"<p>{esc(p)}</p>" for p in paragraphs)
    body = f"""<section class="book-head"><div class="wrap"><h1>{esc(title)}</h1></div></section>
<section class="section"><div class="wrap prose">{ps}</div></section>"""
    return layout(f"{title} — {SITE_NAME}", paragraphs[0][:150], f"/{slug}.html", body)


def sitemap(paths):
    urls = "".join(
        f"<url><loc>{SITE}{p}</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq></url>" for p in paths
    )
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'


def write(rel, content):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def main():
    langs = []
    if LANG == "all":
        langs = sorted(p.stem for p in (BASE / "config").glob("*.json"))
        if not langs:
            langs = ["en"]
    else:
        langs = [LANG]

    for lang in langs:
        activate(lang)
        build_one()
        print(f"[{lang}] built -> {OUT}")


def build_one():
    if OUT.exists():
        for child in sorted(OUT.rglob("*"), reverse=True):
            if child.is_file():
                child.unlink()
            elif child.is_dir():
                child.rmdir()
    OUT.mkdir(parents=True, exist_ok=True)

    pages = ["/", "/best.html", "/about.html", "/disclosure.html", "/privacy.html"]
    write("index.html", index_page())
    write("best.html", best_page())
    for g, v in GENRES.items():
        write(f"genre/{g}.html", genre_page(g, v))
        pages.append(f"/genre/{g}.html")
    for b in BOOKS:
        write(f"book/{b['slug']}.html", book_page(b))
        write(f"novels-like-{b['slug']}.html", like_page(b))
        pages += [f"/book/{b['slug']}.html", f"/novels-like-{b['slug']}.html"]

    write("about.html", static_page("about", tr("about_title"),
                                    [tr("about_p")[0], tr("about_p")[1], tr("about_p")[2]]))
    write("disclosure.html", static_page("disclosure", tr("disclosure_title"),
                                         [tr("disclosure_p")[0], tr("disclosure_p")[1]]))
    write("privacy.html", static_page("privacy", tr("privacy_title"),
                                      [tr("privacy_p")[0], tr("privacy_p")[1]]))
    write("404.html", layout(tr("notfound_title"), tr("notfound_p"),
                             "/404.html", f'<section class="book-head"><div class="wrap"><h1>{tr("notfound_title")}</h1><p><a class="btn" href="/">{tr("notfound_btn")}</a></p></div></section>', noindex=True))

    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    write("sitemap.xml", sitemap(pages))
    if CFG.get("cname"):
        write("CNAME", CFG["cname"].strip() + "\n")
    write("_headers", "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n")
    write("_redirects", "/index.html / 301\n")

    print(f"  {len(list(OUT.rglob('*.html')))} HTML pages")


if __name__ == "__main__":
    main()
