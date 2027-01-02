#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NovelCompass multi-book story site generator (zero dependencies).

Build:
    python3 build.py --lang en

Inputs:
    config/<lang>.json                 site config
    data/promo-map.json                book list + per-book code / link (source of truth)
    data/story.<slug>.<lang>.json      one story per book (legacy: data/story.<lang>.json)
    assets/covers/                     covers referenced by promo-map

Output:
    dist/<lang>/  index (book shelf), /book/<slug>/ (reading page), about, disclosure,
                  privacy, 404, read.html (redirect to the default book)
"""
import json
import html
import sys
import shutil
from pathlib import Path
from datetime import date, datetime, timedelta, timezone

BASE = Path(__file__).resolve().parent


def _arg(flag, default=None):
    if flag in sys.argv:
        i = sys.argv.index(flag)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default


LANG = _arg("--lang", "en")
# Site runs on China time. CI runners are UTC, so a story published just after
# midnight CST would otherwise be filtered as "scheduled" for 8 hours.
CST = timezone(timedelta(hours=8))
_NOW = datetime.now(CST)
TODAY = _NOW.date().isoformat()
YEAR = _NOW.year

CSS = """
:root{--ink:#14161a;--muted:#5f6672;--line:#e6e8ec;--bg:#fbfaf8;--card:#fff;--accent:#b4392f;--accent-2:#8c2a22;--gold:#f4efe6}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.7 -apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
img{max-width:100%}
.wrap{max-width:1060px;margin:0 auto;padding:0 22px}
header.site{border-bottom:1px solid var(--line);background:rgba(251,250,248,.92);position:sticky;top:0;backdrop-filter:blur(8px);z-index:20}
header.site .wrap{display:flex;align-items:center;justify-content:space-between;height:62px}
.brand{font-family:Georgia,"Times New Roman",serif;font-size:21px;letter-spacing:.2px}
.brand span{color:var(--accent)}
nav a{margin-left:20px;font-size:14px;color:var(--muted)}
nav a:hover{color:var(--ink)}
.hero{padding:54px 0 34px;border-bottom:1px solid var(--line)}
.kicker{font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:var(--accent);font-weight:700;margin-bottom:12px}
.hero h1{font-family:Georgia,serif;font-size:44px;line-height:1.12;margin:0 0 12px;letter-spacing:-.6px}
.hero .sub{font-family:Georgia,serif;font-size:19px;color:var(--muted);font-style:italic;margin:0 0 18px}
.hero .hook{font-size:16px;color:#2c3038;max-width:700px;margin:0 0 24px}
@media(max-width:640px){.hero .hook{display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden;margin-bottom:18px}}
.actions{display:flex;gap:12px;flex-wrap:wrap;align-items:center}
.feednote{margin:16px 0 0;font-size:14px;color:var(--muted)}
.feednote a{color:var(--accent);text-decoration:underline}
.btn{display:inline-block;background:var(--accent);color:#fff;padding:12px 22px;border-radius:7px;font-size:15px;font-weight:600;border:0}
.btn:hover{background:var(--accent-2)}
.btn.ghost{background:transparent;color:var(--accent);border:1px solid var(--accent)}
.btn.big{padding:14px 26px;font-size:16px}
.section{padding:40px 0}
.section h2{font-family:Georgia,serif;font-size:27px;margin:0 0 6px}
.section .sub{color:var(--muted);margin:0 0 22px;font-size:15px}
.codewrap{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:10px;padding:24px;margin:8px 0 0}
.codewrap h3{font-family:Georgia,serif;margin:0 0 6px;font-size:21px}
.codewrap p{color:var(--muted);margin:0 0 16px;font-size:14px}
.codebox{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.codehint{color:var(--muted);margin:10px 0 0;font-size:13px}
.code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:30px;letter-spacing:.18em;font-weight:700;background:var(--gold);border:1px dashed #d9c9a8;border-radius:8px;padding:8px 18px;color:#3a2a12}
.copy{background:transparent;border:1px solid var(--line);border-radius:7px;padding:10px 14px;font-size:14px;cursor:pointer;color:var(--muted)}
.copy:hover{border-color:var(--accent);color:var(--accent)}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin:24px 0 0}
.step{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:20px}
.step .n{width:26px;height:26px;border-radius:50%;background:var(--accent);color:#fff;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:700;margin-bottom:10px}
.step h3{margin:0 0 6px;font-size:16px}
.step p{margin:0;color:var(--muted);font-size:14px}
.chapter-list{list-style:none;padding:0;margin:0}
.chapter-list li{background:var(--card);border:1px solid var(--line);border-radius:9px;margin-bottom:10px}
.chapter-list a{display:flex;justify-content:space-between;align-items:center;padding:16px 18px;font-weight:600}
.chapter-list span{color:var(--muted);font-weight:400;font-size:13px}
.prose{max-width:720px}
.prose p{color:#22262e;margin:0 0 18px}
.article-head{padding:46px 0 26px;border-bottom:1px solid var(--line)}
.article-head .head-grid{display:grid;grid-template-columns:196px 1fr;gap:30px;align-items:start}
.article-head .head-cover{width:100%;height:auto;aspect-ratio:2/3;object-fit:cover;border-radius:10px;background:#eceff3;display:block}
.article-head h1{font-family:Georgia,serif;font-size:40px;line-height:1.14;margin:6px 0 10px}
.byline{font-size:12.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);font-weight:700;margin:0 0 12px}
.article-head .meta{font-size:13px;color:var(--muted);display:flex;gap:14px;flex-wrap:wrap}
.chapter{padding:34px 0 8px;border-bottom:1px solid var(--line)}
.chapter h2{font-family:Georgia,serif;font-size:24px;margin:0 0 18px}
.chapter .paras p{font-size:17px;line-height:1.8}
.pill{display:inline-block;font-size:12px;color:var(--muted);border:1px solid var(--line);border-radius:99px;padding:3px 10px;margin:0 6px 6px 0}
.pill.copy{font-family:inherit;background:transparent;cursor:pointer;font-size:13px;padding:8px 14px;margin:0}
.pill.copy:hover{border-color:var(--accent);color:var(--accent)}
.note{font-size:12px;color:var(--muted);border-top:1px dashed var(--line);padding-top:12px;margin-top:28px}
.footer{border-top:1px solid var(--line);margin-top:40px;padding:32px 0 90px;color:var(--muted);font-size:13px}
.footer .wrap{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
.footer a{margin-right:14px}
.sticky{position:fixed;left:0;right:0;bottom:0;background:rgba(20,22,26,.96);color:#fff;z-index:30;display:none}
.sticky .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px;height:64px}
.sticky .lbl{font-size:13px;color:#cfd3da;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sticky .copy,.sticky .btn{white-space:nowrap;flex:0 0 auto}
.sticky .lbl b{color:#fff;letter-spacing:.12em;font-family:ui-monospace,Menlo,monospace}
@media(max-width:480px){.sticky .lbl-brand{display:none}}
.sticky .copy{color:#cfd3da;border-color:rgba(255,255,255,.26);padding:10px 14px;font-size:13px;min-height:44px;display:inline-flex;align-items:center}
.sticky .copy:hover{color:#fff;border-color:#fff}
.sticky .btn{padding:10px 18px;font-size:14px;min-height:44px;display:inline-flex;align-items:center}
.books{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:22px;margin-top:6px}
.books.single{grid-template-columns:minmax(0,300px)}
.book{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
.book .cover{width:100%;height:auto;aspect-ratio:2/3;object-fit:cover;background:#eceff3;display:block}
.book .body{padding:15px 15px 17px;display:flex;flex-direction:column;gap:8px;flex:1}
.book h3{font-family:Georgia,serif;font-size:17.5px;line-height:1.32;margin:0}
.book .meta{font-size:11.5px;letter-spacing:.07em;text-transform:uppercase;color:var(--accent);font-weight:700}
.book p.blurb{margin:0;color:var(--muted);font-size:13.5px;line-height:1.55;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.book .btn{margin-top:auto;padding:10px 14px;font-size:14px;text-align:center}
.book.soon{opacity:.72}
.book.soon .btn{background:transparent;color:var(--muted);border:1px dashed var(--line)}
.also{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:16px;margin-top:18px}
.also a{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px}
.also b{display:block;font-family:Georgia,serif;font-size:15px;line-height:1.3;margin-bottom:4px}
.also span{font-size:12.5px;color:var(--muted)}
@media(max-width:640px){
 .hero h1{font-size:31px}.hero{padding:36px 0 24px}.article-head h1{font-size:29px}
 .article-head .head-grid{grid-template-columns:132px 1fr;gap:18px}
 .article-head .head-cover{border-radius:8px}
 nav a{margin-left:12px}.code{font-size:26px;letter-spacing:.14em}
 .sticky{display:block}.footer{padding-bottom:96px}
}
"""


def esc(s):
    return html.escape(str(s), quote=True)


def clip(s, n):
    """Truncate on a word boundary so meta/blurbs never end mid-word."""
    s = " ".join(str(s or "").split())
    if len(s) <= n:
        return s
    cut = s[:n].rstrip()
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut.rstrip(" ,.;:—-") + "…"


def serial_label(st, meta=None):
    """Status shown on cards and book pages. A serial must not read as finished."""
    meta = meta or {}
    raw = (str(st.get("status") or meta.get("status") or "complete")).strip().lower()
    if raw in ("ongoing", "serial", "wip", "in progress"):
        return "Ongoing serial"
    return "Complete"


def is_ongoing(st, meta=None):
    return serial_label(st, meta) == "Ongoing serial"


def chapters_label(n):
    return "Free opening" if n == 1 else f"{n} chapters"


def load_cfg(lang):
    return json.loads((BASE / "config" / f"{lang}.json").read_text(encoding="utf-8"))


CFG = load_cfg(LANG)
SITE = CFG["site_url"].rstrip("/")
SITE_NAME = CFG["site_name"]
BRAND = CFG["promo"]["brand"]
PLATFORMS = CFG.get("platforms", {}) or {}
DEFAULT_SLUG = CFG.get("default_slug", "") or ""


def is_original(meta):
    """Original serial fiction written for this site: no platform, no code, no affiliate link."""
    return ((meta.get("platform") or "").strip().lower() == "original"
            or (meta.get("apply_status") or "").strip().lower() == "original")


def platform_brand(meta):
    key = (meta.get("platform") or "goodnovel").strip().lower()
    return ((PLATFORMS.get(key) or {}).get("brand") or BRAND)


def story_author(meta, st=None):
    """Byline for original fiction. Empty means the site itself is the author of record."""
    return (((st or {}).get("author") or meta.get("author") or "")).strip()


def book_download(meta):
    """Per-book promo link only. Empty means the platform has code-only attribution."""
    return (meta.get("promo_url") or "").strip()
HOLD = set(CFG.get("story_hold", []) or [])

PROMO = json.loads((BASE / "data" / "promo-map.json").read_text(encoding="utf-8"))
ALL_BOOKS = PROMO.get("books", [])


def story_file(slug):
    p = BASE / "data" / f"story.{slug}.{LANG}.json"
    if p.exists():
        return p
    if slug == DEFAULT_SLUG:
        legacy = BASE / "data" / f"story.{LANG}.json"
        if legacy.exists():
            return legacy
    return None


def load_story(slug):
    p = story_file(slug)
    if not p:
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None
    if not data.get("chapters"):
        return None
    return data


SHELF = []
for _b in ALL_BOOKS:
    if (_b.get("apply_status") or "").strip().lower() not in ("applied", "original"):
        continue
    if not _b.get("title"):
        continue
    if (_b.get("publish_date") or "") > TODAY:
        continue  # scheduled: not published yet
    if is_original(_b):
        # Original fiction: no platform, no code, no affiliate link.
        story = None if _b["slug"] in HOLD else load_story(_b["slug"])
        SHELF.append({"meta": _b, "story": story})
        continue
    # promo_url is optional: some platforms attribute by in-app code only.
    if not _b.get("code"):
        continue
    story = None if _b["slug"] in HOLD else load_story(_b["slug"])
    SHELF.append({"meta": _b, "story": story})

SHELF.sort(key=lambda e: e["meta"].get("index", 999))
SHELF.sort(key=lambda e: e["meta"].get("apply_date", ""), reverse=True)
SHELF.sort(key=lambda e: e["meta"]["slug"] != DEFAULT_SLUG)
READY = [e for e in SHELF if e["story"]]
ALL_ORIGINAL = bool(READY) and all(is_original(e["meta"]) for e in READY)
FOOTER_NOTE = ("Original serial fiction." if ALL_ORIGINAL
               else "Promotional story page. Some links are affiliate links.")
MULTI_PLATFORM = len({(b.get("platform") or "goodnovel").strip().lower() for b in ALL_BOOKS}) > 1
HOME_BRAND = (sorted({platform_brand(e["meta"]) for e in READY})[0]
               if len({platform_brand(e["meta"]) for e in READY}) == 1 else "the reading app")
OUT = BASE / "dist" / LANG


def book_path(slug):
    return f"/book/{slug}/"


def cover_url(meta):
    c = (meta.get("cover") or "").strip()
    if not c:
        return ""
    rel = c.lstrip("/")
    name = rel.rsplit("/", 1)[-1]
    thumb = BASE / "assets" / "covers" / "thumbs" / name
    if thumb.is_file():
        return "/assets/covers/thumbs/" + name
    return "/" + rel


def code_card(heading, blurb, code, download, brand=None):
    brand = brand or BRAND
    action = (f'<a class="btn" href="{esc(download)}" rel="sponsored nofollow noopener" '
              f'target="_blank">Get the {esc(brand)} app</a>') if download else ""
    hint = "" if download else (
        f'<p class="codehint">Open the {esc(brand)} app on your phone and search this code.</p>'
    )
    return f"""<div class="codewrap">
<h3>{esc(heading)}</h3>
<p>{esc(blurb)}</p>
<div class="codebox">
<span class="code js-promo-code">{esc(code)}</span>
<button class="copy" data-copy="{esc(code)}">Copy code</button>
{action}
</div>
{hint}
</div>"""


def steps_html(code, brand=None, has_link=True):
    brand = brand or BRAND
    if has_link:
        first = f'<p>Tap the button and install {esc(brand)} on your phone.</p>'
    else:
        first = f'<p>Open your phone\'s app store and install {esc(brand)}.</p>'
    return f"""<div class="steps">
<div class="step"><div class="n">1</div><h3>Download the app</h3>{first}</div>
<div class="step"><div class="n">2</div><h3>Search the code</h3><p>Open the app, tap search, and enter <b>{esc(code)}</b> exactly as shown.</p></div>
<div class="step"><div class="n">3</div><h3>Open this book</h3><p>Each book has its own code. This code opens this story, in the app.</p></div>
</div>"""


def sticky_html(code, download, brand=None):
    brand = brand or BRAND
    action = (f'<a class="btn" href="{esc(download)}" rel="sponsored nofollow noopener" '
              f'target="_blank">Get the app</a>') if download else ""
    return f"""<div class="sticky"><div class="wrap">
<div class="lbl"><span class="lbl-brand">{esc(brand)} · </span>code <b>{esc(code)}</b></div>
<button class="copy" data-copy="{esc(code)}">Copy</button>
{action}
</div></div>"""


def layout(title, desc, path, body, jsonld=None, code=None, download=None, noindex=False,
           image=None, og_type="article", brand=None, author=None):
    canonical = SITE + path
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    by_meta = ""
    if author:
        by_meta = (f'<meta name="author" content="{esc(author)}">\n'
                   f'<meta property="article:author" content="{esc(author)}">\n')
    bing = ""
    if CFG.get("bing_site_verification"):
        bing = f'<meta name="msvalidate.01" content="{esc(CFG["bing_site_verification"])}">\n'
    sticky = sticky_html(code, download, brand) if code else ""
    og_image = ""
    if image:
        og_image = (
            f'<meta property="og:image" content="{esc(image)}">\n'
            '<meta property="og:image:width" content="600">\n'
            '<meta property="og:image:height" content="900">\n'
            '<meta property="og:image:alt" content="' + esc(title) + '">\n'
            f'<meta name="twitter:image" content="{esc(image)}">\n'
        )
    return f"""<!doctype html>
<html lang="{esc(CFG['lang'])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<link rel="alternate" type="application/rss+xml" title="{esc(SITE_NAME)} — all stories" href="/feed.xml">
<link rel="alternate" type="application/rss+xml" title="{esc(SITE_NAME)} — original fiction" href="/feed/originals.xml">
{robots}{bing}{by_meta}
<meta property="og:type" content="{esc(og_type)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:site_name" content="{esc(SITE_NAME)}">
{og_image}<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='18' fill='%23b4392f'/><text x='50' y='68' font-size='54' text-anchor='middle' fill='white' font-family='Georgia'>N</text></svg>">
<style>{CSS}</style>
{ld}
</head>
<body>
<header class="site"><div class="wrap">
<a class="brand" href="/">{esc(SITE_NAME).replace(esc(CFG.get('brand_accent','Compass')), '<span>'+esc(CFG.get('brand_accent','Compass'))+'</span>', 1)}</a>
<nav><a href="/">Books</a><a href="/about.html">About</a></nav>
</div></header>
{body}
<footer class="footer"><div class="wrap">
<div>© {YEAR} {esc(SITE_NAME)}. {esc(FOOTER_NOTE)}</div>
<div><a href="/about.html">About</a><a href="/disclosure.html">Disclosure</a><a href="/privacy.html">Privacy</a><a href="/feed.xml">RSS</a></div>
</div></footer>
{sticky}
<script>
document.querySelectorAll('.copy').forEach(function(b){{
  b.addEventListener('click', function(){{
    var t=b.getAttribute('data-copy'), o=b.textContent;
    var done=function(){{b.textContent='Copied';setTimeout(function(){{b.textContent=o;}},1600);}};
    if(navigator.clipboard&&navigator.clipboard.writeText){{navigator.clipboard.writeText(t).then(done).catch(function(){{fallback();}});}}
    else{{fallback();}}
    function fallback(){{var i=document.createElement('input');i.value=t;document.body.appendChild(i);i.select();try{{document.execCommand('copy');done();}}catch(e){{}}document.body.removeChild(i);}}
  }});
}});
</script>
</body></html>"""


def book_card(entry, eager=False):
    m, st = entry["meta"], entry["story"]
    cu = cover_url(m)
    priority = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    img = f'<img class="cover" src="{esc(cu)}" alt="{esc(m["title"])}" {priority} width="600" height="900">' if cu else ""
    if st:
        blurb = st.get("hook") or st.get("subtitle") or ""
        meta_line = chapters_label(len(st["chapters"]))
        if is_original(m):
            meta_line = f"{meta_line} · {serial_label(st, m)}"
            action_word = "Read the latest" if is_ongoing(st, m) else "Read the story"
            action = f'<a class="btn" href="{esc(book_path(m["slug"]))}">{action_word}</a>'
        else:
            if MULTI_PLATFORM:
                meta_line = f'{meta_line} · {platform_brand(m)}'
            action = f'<a class="btn" href="{esc(book_path(m["slug"]))}">Read the opening</a>'
        cls = "book"
    else:
        blurb = "Opening pages are being prepared. This book has its own code."
        meta_line = "Coming this week"
        action = '<span class="btn">In the app</span>'
        cls = "book soon"
    return f"""<article class="{cls}">{img}
<div class="body">
<div class="meta">{esc(meta_line)}</div>
<h3>{esc(m["title"])}</h3>
{f'<div class="byline">{esc(story_author(m, st))}</div>' if story_author(m, st) else ''}
<p class="blurb">{esc(clip(blurb, 150))}</p>
{action}
</div></article>"""


def index_page():
    ready_cards = "".join(book_card(e, eager=(i < 2)) for i, e in enumerate(READY))
    soon_cards = "".join(book_card(e) for e in SHELF if not e["story"])
    soon_block = f"""
<section class="section"><div class="wrap">
<h2>Coming this week</h2>
<p class="sub">Codes are live for these titles. The opening pages go up as they are finished.</p>
<div class="books">{soon_cards}</div>
</div></section>""" if soon_cards else ""
    if READY:
        first = READY[0]["meta"]
        start_btn = f'<a class="btn big" href="{esc(book_path(first["slug"]))}">Start with {esc(first["title"][:34])}</a>'
    else:
        start_btn = '<a class="btn big" href="/about.html">How it works</a>'
    all_original = bool(READY) and all(is_original(e["meta"]) for e in READY)
    if READY and all_original:
        kicker = f"{len(READY)} original stor{'y' if len(READY) == 1 else 'ies'} · complete"
        hero_h1 = "Read the whole story. No app, no code."
        hook = ("Every story on this shelf is original fiction written for this site and published "
                "here in full, chapter by chapter. Nothing is locked behind an install.")
        shelf_block = f"""
<section class="section"><div class="wrap">
<h2>Available now</h2>
<p class="sub">Original stories, complete and free to read in the browser.</p>
<div class="books{" single" if len(READY)==1 else ""}">{ready_cards}</div>
</div></section>"""
    elif READY:
        originals = [e for e in READY if is_original(e["meta"])]
        coded = len(READY) - len(originals)
        parts = []
        if originals:
            parts.append(f"{len(originals)} original stor{'y' if len(originals) == 1 else 'ies'} free in full")
        if coded:
            parts.append(f"{coded} book{'' if coded == 1 else 's'} with a code")
        kicker = f"{len(READY)} books · " + " · ".join(parts)
        hero_h1 = "Read the opening here. Finish the originals here too."
        hook = (f"The originals on this shelf are written for this site and published in full, chapter by "
                f"chapter, with nothing locked and no app needed. The licensed titles open free here as well; "
                f"to keep reading one of those, install {esc(HOME_BRAND)} and search the code printed on its page — "
                "each title has its own code, so the app opens exactly the one you picked.")
        shelf_block = f"""
<section class="section"><div class="wrap">
<h2>Available now</h2>
<p class="sub">Free opening chapters. A different code unlocks each book in the app.</p>
<div class="books{" single" if len(READY)==1 else ""}">{ready_cards}</div>
</div></section>"""
    else:
        kicker = "New titles in preparation"
        hero_h1 = "A new shelf is being written."
        hook = ("The earlier titles have been withdrawn from the platform. New original stories are "
                "in preparation and will appear here as they are finished.")
        shelf_block = ""
    body = f"""
<section class="hero"><div class="wrap">
<div class="kicker">{kicker}</div>
<h1>{hero_h1}</h1>
<p class="sub">{esc(CFG.get('tagline',''))}</p>
<p class="hook">{hook}</p>
<div class="actions">
{start_btn}
<a class="btn ghost big" href="/about.html">How it works</a>
</div>
<p class="feednote">Follow new chapters by RSS: <a href="/feed.xml">all stories</a> · <a href="/feed/originals.xml">original fiction</a></p>
</div></section>
{shelf_block}
{soon_block}
"""
    jsonld = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": f"{SITE_NAME} books",
        "itemListElement": [
            {"@type": "ListItem", "position": n,
             "url": SITE + book_path(e["meta"]["slug"]),
             "name": e["meta"]["title"]}
            for n, e in enumerate(READY, 1)
        ],
    }
    if READY and all_original:
        desc = (f"Read {len(READY)} original "
                + ("story" if len(READY) == 1 else "stories")
                + f" in full on {SITE_NAME}. Free, in the browser, no app required.")
        page_title = f"{SITE_NAME} — Original stories, read in full"
    elif READY:
        desc = (f"Read free opening chapters of {len(READY)} "
                + ("story" if len(READY) == 1 else "stories")
                + f", then continue in {HOME_BRAND} with that book's own code.")
        page_title = f"{SITE_NAME} — Read the opening, continue in the app"
    else:
        desc = f"{SITE_NAME}: new original serial fiction is in preparation. The earlier titles have been withdrawn."
        page_title = f"{SITE_NAME} — New titles in preparation"
    home_img = (SITE + cover_url(READY[0]["meta"])) if READY and cover_url(READY[0]["meta"]) else None
    return layout(page_title, desc, "/", body, jsonld,
                  image=home_img, og_type="website")


def chapter_path(slug, cid):
    return f"/book/{slug}/{cid}/"


def original_book_page(entry):
    """Original story landing page: cover, contents, about. Chapters get their own pages."""
    m, st = entry["meta"], entry["story"]
    chs = st["chapters"]
    chapter_label = chapters_label(len(chs))
    status_label = serial_label(st, m)
    by = story_author(m, st)
    byline_html = f'<p class="byline">by {esc(by)}</p>' if by else ""
    credit = f'{esc(by)}' if by else esc(SITE_NAME)
    tags = "".join(f'<span class="pill">{esc(t)}</span>' for t in st.get("tags", []))
    others = [e for e in READY if e["meta"]["slug"] != m["slug"]][:4]
    also = "".join(
        f'<a href="{esc(book_path(e["meta"]["slug"]))}"><b>{esc(e["meta"]["title"])}</b>'
        f'<span>{chapters_label(len(e["story"]["chapters"]))}</span></a>' for e in others
    )
    also_block = f"""
<section class="section"><div class="wrap">
<h2>More from the shelf</h2><p class="sub">Original stories, published here in full.</p>
<div class="also">{also}</div>
</div></section>""" if also else ""
    cu = cover_url(m)
    cover_html = (
        f'<img class="head-cover" src="{esc(cu)}" alt="{esc(m["title"])} cover" '
        'width="600" height="900" loading="eager" fetchpriority="high">'
    ) if cu else ""
    toc = "".join(
        f'<a href="{esc(chapter_path(m["slug"], c["id"]))}"><b>{esc(c["title"])}</b>'
        f'<span>{len(c["paragraphs"])} paragraphs</span></a>' for c in chs
    )
    first = chapter_path(m["slug"], chs[0]["id"])
    body = f"""
<section class="article-head"><div class="wrap"><div class="head-grid">
{cover_html}
<div>
<div class="kicker">{esc(st.get('genre_label') or 'Story')} · Original</div>
<h1>{esc(m['title'])}</h1>
{byline_html}
<p style="color:var(--muted);max-width:700px;margin:0 0 14px">{esc(st.get('subtitle',''))}</p>
<div class="meta"><span>{chapter_label}</span><span>{status_label}</span><span>Updated {TODAY}</span></div>
<div class="actions" style="margin-top:18px">
<a class="btn" href="{esc(first)}">Start reading</a>
</div>
</div>
</div></div></section>
<section class="section"><div class="wrap">
<h2>Contents</h2><p class="sub">Every chapter, free to read in the browser.</p>
<div class="also">{toc}</div>
</div></section>
{also_block}
<section class="section"><div class="wrap prose">
<h2>About this story</h2>
<p>{esc(st.get('hook',''))}</p>
<p>This is an original story written for {esc(SITE_NAME)} and published here in full. There is no app to install, no code to enter and no affiliate link on this page.</p>
<div>{tags}</div>
<div class="note">Original fiction. © {YEAR} {credit}. All rights reserved.</div>
</div></section>
"""
    jsonld = {
        "@context": "https://schema.org",
        "@type": "Book",
        "name": m["title"],
        "description": clip(st.get("hook") or st.get("subtitle") or "", 300),
        "inLanguage": CFG["lang"],
        "genre": st.get("genre_label", ""),
        "image": (SITE + cu) if cu else "",
        "url": SITE + book_path(m["slug"]),
        "author": ({"@type": "Person", "name": by} if by
                   else {"@type": "Organization", "name": SITE_NAME}),
        "numberOfPages": len(chs),
        "hasPart": [{"@type": "Chapter", "name": c["title"], "position": i + 1,
                     "url": SITE + chapter_path(m["slug"], c["id"])}
                    for i, c in enumerate(chs)],
    }
    desc = clip(st.get("hook") or st.get("subtitle") or m["title"], 155)
    return layout(f"{m['title']} — {chapter_label}, read free in full", desc,
                  book_path(m["slug"]), body, jsonld,
                  image=(SITE + cu) if cu else None, author=by or None)


def original_chapter_page(entry, idx):
    """One chapter on its own URL, with prev/next and a way back to the contents."""
    m, st = entry["meta"], entry["story"]
    chs = st["chapters"]
    c = chs[idx]
    by = story_author(m, st)
    credit = f'{esc(by)}' if by else esc(SITE_NAME)
    paras = "".join(f"<p>{esc(x)}</p>" for x in c["paragraphs"])
    path = chapter_path(m["slug"], c["id"])
    prev_c = chs[idx - 1] if idx > 0 else None
    next_c = chs[idx + 1] if idx + 1 < len(chs) else None
    nav = []
    if prev_c:
        nav.append(f'<a class="btn ghost" href="{esc(chapter_path(m["slug"], prev_c["id"]))}">'
                   f'Previous</a>')
    nav.append(f'<a class="btn ghost" href="{esc(book_path(m["slug"]))}">Contents</a>')
    if next_c:
        nav.append(f'<a class="btn" href="{esc(chapter_path(m["slug"], next_c["id"]))}">'
                   f'Next chapter</a>')
    else:
        nav.append(f'<a class="btn" href="{esc(book_path(m["slug"]))}">Back to contents</a>')
    nav_html = "".join(nav)
    body = f"""
<section class="article-head"><div class="wrap prose">
<p class="kicker"><a href="{esc(book_path(m["slug"]))}">{esc(m['title'])}</a> · Chapter {idx + 1} of {len(chs)}</p>
<h1>{esc(c['title'])}</h1>
</div></section>
<section class="chapter" id="{esc(c['id'])}"><div class="wrap prose">
<div class="paras">{paras}</div>
</div></section>
<section class="section"><div class="wrap prose">
<div class="actions">{nav_html}</div>
<div class="note">Original fiction. © {YEAR} {credit}. All rights reserved.</div>
</div></section>
"""
    jsonld = {
        "@context": "https://schema.org",
        "@type": "Chapter",
        "name": c["title"],
        "position": idx + 1,
        "url": SITE + path,
        "inLanguage": CFG["lang"],
        "isPartOf": {"@type": "Book", "name": m["title"], "url": SITE + book_path(m["slug"])},
        "author": ({"@type": "Person", "name": by} if by
                   else {"@type": "Organization", "name": SITE_NAME}),
    }
    desc = clip(" ".join(c["paragraphs"][:2]) or c["title"], 155)
    return layout(f"{c['title']} — {m['title']} (Chapter {idx + 1})", desc, path, body, jsonld,
                  author=by or None)


def book_page(entry):
    if is_original(entry["meta"]):
        return original_book_page(entry)
    m, st = entry["meta"], entry["story"]
    code, download = m["code"], book_download(m)
    brand = platform_brand(m)
    has_link = bool(download)
    keep_blurb = ("Download " + brand + ", open it, and search this book's code:") if has_link \
        else ("The rest of this book is in the app. Search this book's code:")
    chs = st["chapters"]
    chapter_label = chapters_label(len(chs))
    parts = []
    for idx, c in enumerate(chs):
        paras = "".join(f"<p>{esc(x)}</p>" for x in c["paragraphs"])
        cta = ""
        if idx == 0:
            cta = code_card("Keep reading in the app", keep_blurb, code, download, brand)
        elif idx == len(chs) - 1:
            cta = code_card("This is the end of the free opening", "The rest of the book is in the app. Search this code:", code, download, brand)
        parts.append(f"""
<section class="chapter" id="{esc(c['id'])}"><div class="wrap prose">
<h2>{esc(c['title'])}</h2>
<div class="paras">{paras}</div>
{cta}
</div></section>""")
    chapters_html = "".join(parts)
    by = story_author(m, st)
    byline_html = f'<p class="byline">by {esc(by)}</p>' if by else ""
    credit = f'{esc(by)}' if by else esc(SITE_NAME)
    tags = "".join(f'<span class="pill">{esc(t)}</span>' for t in st.get("tags", []))
    others = [e for e in READY if e["meta"]["slug"] != m["slug"]][:4]
    also = "".join(
        f'<a href="{esc(book_path(e["meta"]["slug"]))}"><b>{esc(e["meta"]["title"])}</b>'
        f'<span>{chapters_label(len(e["story"]["chapters"]))}</span></a>' for e in others
    )
    also_block = f"""
<section class="section"><div class="wrap">
<h2>More books</h2><p class="sub">Same pattern: free opening here, own code in the app.</p>
<div class="also">{also}</div>
</div></section>""" if also else ""
    cu = cover_url(m)
    cover_html = (
        f'<img class="head-cover" src="{esc(cu)}" alt="{esc(m["title"])} cover" '
        'width="600" height="900" loading="eager" fetchpriority="high">'
    ) if cu else ""
    if has_link:
        head_action = (
            f'<a class="btn" href="{esc(download)}" rel="sponsored nofollow noopener" '
            f'target="_blank">Get the {esc(brand)} app</a>\n'
        )
        howto_open = f"Install {esc(brand)}, then search <b>{esc(code)}</b> inside the app."
        note = ('Promotional story page. We may earn a commission when you install the app '
                'through our link and use this code, at no extra cost to you. '
                '<a href="/disclosure.html">Full disclosure</a>.')
    else:
        head_action = ""
        howto_open = (f"Install {esc(brand)} on your phone, then search <b>{esc(code)}</b> "
                      "inside the app. This platform has no web landing page, so the code is "
                      "the only thing you need.")
        note = ('Promotional story page. This book is hosted on a platform that credits readers '
                'by the code entered inside the app, so there is no affiliate link for it here. '
                '<a href="/disclosure.html">Full disclosure</a>.')
    body = f"""
<section class="article-head"><div class="wrap"><div class="head-grid">
{cover_html}
<div>
<div class="kicker">{esc(st.get('genre_label') or 'Story')}</div>
<h1>{esc(m['title'])}</h1>
{byline_html}
<p style="color:var(--muted);max-width:700px;margin:0 0 14px">{esc(st.get('subtitle',''))}</p>
<div class="meta"><span>{chapter_label}</span><span>Code: {esc(code)}</span><span>Updated {TODAY}</span></div>
<div class="actions" style="margin-top:18px">
{head_action}<button class="pill copy" data-copy="{esc(code)}" title="Copy this book's code">Code {esc(code)} · tap to copy</button>
</div>
</div>
</div></div></section>
{chapters_html}
{also_block}
<section class="section"><div class="wrap prose">
<h2>How to keep reading</h2>
<p>This page ends where the app begins. {howto_open} This code is tied to this book only — it is how the app knows which story to open for you.</p>
{steps_html(code, brand, has_link)}
<div>{tags}</div>
<div class="note">{note}</div>
</div></section>
"""
    jsonld = {
        "@context": "https://schema.org",
        "@type": "Book",
        "name": m["title"],
        "description": clip(st.get("hook") or st.get("subtitle") or "", 300),
        "inLanguage": CFG["lang"],
        "genre": st.get("genre_label", ""),
        "image": (SITE + cover_url(m)) if cover_url(m) else "",
        "url": SITE + book_path(m["slug"]),
        "hasPart": [{"@type": "Chapter", "name": c["title"],
                     "url": SITE + book_path(m["slug"]) + "#" + c["id"]} for c in chs],
    }
    desc = clip(st.get("hook") or st.get("subtitle") or m["title"], 155)
    return layout(f"{m['title']} — Read the Opening", desc, book_path(m["slug"]), body, jsonld,
                  code, download, image=(SITE + cu) if cu else None, brand=brand)


def read_redirect():
    heading = READY[0]["meta"]["title"] if READY else "Books"
    if READY:
        target = book_path(READY[0]["meta"]["slug"])
        link = f'<p><a class="btn" href="{esc(target)}">Continue to the story</a></p>'
    else:
        target = "/"
        link = '<p><a class="btn" href="/">Back to the books</a></p>'
    return f"""<!doctype html><html lang="{esc(CFG['lang'])}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(heading)}</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='18' fill='%23b4392f'/><text x='50' y='68' font-size='54' text-anchor='middle' fill='white' font-family='Georgia'>N</text></svg>">
<link rel="canonical" href="{esc(SITE + target)}">
<meta http-equiv="refresh" content="0;url={esc(target)}">
<meta name="robots" content="noindex">
</head><body><section class="article-head"><div class="wrap">
<h1>{esc(heading)}</h1>{link}
</div></section></body></html>"""


def static_page(slug, title, paragraphs):
    ps = "".join(f"<p>{esc(p)}</p>" for p in paragraphs)
    body = f"""<section class="article-head"><div class="wrap"><h1>{esc(title)}</h1></div></section>
<section class="section"><div class="wrap prose">{ps}</div></section>"""
    return layout(f"{title} — {SITE_NAME}", clip(paragraphs[0], 150), f"/{slug}.html", body)


def rfc822(d):
    """RFC 822 date for RSS pubDate, pinned to Asia/Shanghai."""
    try:
        dt = datetime.strptime(d, "%Y-%m-%d").replace(tzinfo=CST)
    except Exception:
        dt = _NOW
    return dt.strftime("%a, %d %b %Y %H:%M:%S %z")


def rss_feed(entries, title, desc, self_path):
    items = []
    for e in entries:
        m = e["meta"]
        st = e.get("story") or {}
        link = SITE + book_path(m["slug"])
        summary = (st.get("subtitle") or st.get("hook") or "").strip()
        if not summary:
            chs = st.get("chapters") or []
            if chs and chs[0].get("paragraphs"):
                summary = clip(chs[0]["paragraphs"][0], 300)
        if not summary:
            summary = m.get("title") or ""
        chs = st.get("chapters") or []
        if st.get("status") == "ongoing" and chs:
            summary = f"{summary} Ongoing, {len(chs)} chapters so far."
        author = story_author(m, st) or SITE_NAME
        # `updated` in the story JSON (or promo-map entry) moves the item to the top
        # of the feed when new chapters land; falls back to the publish date.
        pub = st.get("updated") or m.get("updated") or m.get("publish_date") or TODAY
        items.append(
            "<item>"
            f"<title>{esc(m['title'])}</title>"
            f"<link>{esc(link)}</link>"
            f'<guid isPermaLink="true">{esc(link)}</guid>'
            f"<pubDate>{rfc822(pub)}</pubDate>"
            f"<dc:creator>{esc(author)}</dc:creator>"
            f"<description>{esc(summary)}</description>"
            "</item>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/">\n<channel>'
        f"<title>{esc(title)}</title>"
        f"<link>{esc(SITE + '/')}</link>"
        f"<description>{esc(desc)}</description>"
        "<language>en</language>"
        f"<lastBuildDate>{rfc822(TODAY)}</lastBuildDate>"
        f'<atom:link href="{esc(SITE + self_path)}" rel="self" type="application/rss+xml"/>'
        + "".join(items)
        + "</channel>\n</rss>\n"
    )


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
    if OUT.exists():
        for child in sorted(OUT.rglob("*"), reverse=True):
            if child.is_file():
                child.unlink()
            elif child.is_dir():
                child.rmdir()
    OUT.mkdir(parents=True, exist_ok=True)

    if READY and not ALL_ORIGINAL:
        about = [
            f"{SITE_NAME} is a reading shelf for full-length serial fiction. For each book we publish the opening chapters here, free, then point readers to the app that hosts the complete book.",
            "Every book has its own code. The code is what tells the app which story to open, so a reader who picks one book never lands inside another.",
            "We do not sell personal data, we do not run pop-up ads, and we do not publish fake ratings or invented reviews.",
            "Every page that contains an affiliate link says so, in plain language.",
        ]
        shelf_brands = " and ".join(sorted({platform_brand(e["meta"]) for e in SHELF})) or BRAND
        disclosure = [
            f"This site is promotional. For books hosted on {shelf_brands}, if you install the app and enter the code shown on a book page, we may earn a commission. The price you pay is the same. Some book pages carry no link at all, because that platform credits readers only by the code entered inside the app.",
            "Each code is ours and is tied to one book. It is how the platform attributes a new reader to that book. If you install the app without entering the code, we are not credited.",
            "We only promote apps we have opened ourselves. A commission never changes what we publish about a story.",
        ]
    else:
        about = [
            f"{SITE_NAME} publishes original serial fiction written for this site.",
            "Every story is published here in full, chapter by chapter, and read in the browser. There is no app to install, no code to enter, and no paywall between the first chapter and the last.",
            "We do not sell personal data, we do not run pop-up ads, and we do not publish fake ratings or invented reviews.",
            "If a page ever contains an affiliate link, it says so in plain language.",
        ]
        disclosure = [
            "This site currently carries no affiliate links. The earlier promotional titles have been withdrawn from the platform and removed from this site.",
            "The stories published here are original work written for this site. They are not licensed from, or syndicated by, any other platform.",
            "If affiliate links are added in future, every page that contains one will say so in plain language, next to the link.",
        ]
    privacy = [
        "We do not ask for an account, an email address or a phone number to read these pages.",
        "These pages set no advertising cookies and we do not track individual readers. We do not sell or share personal data.",
        "When you install or open an app linked from this site, that platform's own privacy policy applies to everything you do inside the app.",
    ]

    covers = BASE / "assets" / "covers"
    if covers.is_dir():
        for img in covers.rglob("*"):
            if img.is_file() and img.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
                dest = OUT / "assets" / "covers" / img.relative_to(covers)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(img, dest)

    write("index.html", index_page())
    chapter_urls = []
    for e in READY:
        write("book/" + e["meta"]["slug"] + "/index.html", book_page(e))
        if is_original(e["meta"]):
            for i, c in enumerate(e["story"]["chapters"]):
                write("book/" + e["meta"]["slug"] + "/" + c["id"] + "/index.html",
                      original_chapter_page(e, i))
                chapter_urls.append(chapter_path(e["meta"]["slug"], c["id"]))
    write("read.html", read_redirect())
    write("about.html", static_page("about", "About", about))
    write("disclosure.html", static_page("disclosure", "Affiliate Disclosure", disclosure))
    write("privacy.html", static_page("privacy", "Privacy Policy", privacy))
    write("404.html", layout("Page not found", "The page you requested does not exist.", "/404.html",
                             '<section class="article-head"><div class="wrap"><h1>Page not found</h1>'
                             '<p><a class="btn" href="/">Back to the story</a></p></div></section>', noindex=True))

    pages = (["/", "/about.html", "/disclosure.html", "/privacy.html"]
             + [book_path(e["meta"]["slug"]) for e in READY] + chapter_urls)
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    write("sitemap.xml", sitemap(pages))

    feed_entries = sorted(READY, key=lambda e: (e["meta"].get("publish_date") or ""), reverse=True)
    write("feed.xml", rss_feed(
        feed_entries,
        f"{SITE_NAME} — all stories",
        f"Every story on {SITE_NAME}, newest first. Original fiction, published here in full.",
        "/feed.xml"))
    orig_entries = [e for e in feed_entries if is_original(e["meta"])]
    write("feed/originals.xml", rss_feed(
        orig_entries,
        f"{SITE_NAME} — original fiction",
        f"Original serial fiction written for {SITE_NAME}. New chapters as they are published.",
        "/feed/originals.xml"))
    if CFG.get("cname"):
        write("CNAME", CFG["cname"].strip() + "\n")
    write("_headers", "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n")
    write("_redirects", "/index.html / 301\n")

    print(f"[{LANG}] built -> {OUT}")
    print(f"  {len(list(OUT.rglob('*.html')))} HTML pages")


if __name__ == "__main__":
    main()
