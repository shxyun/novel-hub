#!/usr/bin/env python3
"""Fetch platform free chapters from KOC promo landing pages.

GoodNovel / NovelMaster KOC pages (e.g. goodnovelclub.com/goodnovel/koc?...) embed
`window.__NUXT__` with `data[0].bookinfo.freeContents` -- the platform's free
chapters in full plain text. Those pages are the same URLs already recorded in
data/promo-map.json as `promo_url`, so the source text can be recovered without
any login, proxy or anti-bot circumvention.

Writes assets/sources/<slug>.txt, which is gitignored and must never be committed
or published. Used only for local originality checking.

Usage:
  python3 scripts/fetch-sources.py            # all entries with promo_url
  python3 scripts/fetch-sources.py --only a,b # selected slugs
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROMO = ROOT / "data" / "promo-map.json"
OUT = ROOT / "assets" / "sources"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
NODE = "/usr/bin/node"


def load_entries():
    data = json.loads(PROMO.read_text(encoding="utf-8"))
    return data if isinstance(data, list) else data.get("books", [])


def fetch_html(url):
    proc = subprocess.run(
        ["curl", "-sS", "-L", "-m", "60",
         "--retry", "3", "--retry-delay", "4", "--retry-all-errors",
         "--compressed", "-A", UA, url],
        capture_output=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode("utf-8", "ignore").strip()[:200])
    return proc.stdout.decode("utf-8", "ignore")


def extract_nuxt(html):
    m = re.search(r"window\.__NUXT__\s*=", html)
    if not m:
        raise RuntimeError("no window.__NUXT__ in page")
    end = html.find("</script>", m.end())
    code = html[m.start(): end if end != -1 else len(html)]
    js = "global.window={};" + code + ";process.stdout.write(JSON.stringify(window.__NUXT__));"
    proc = subprocess.run([NODE, "-e", js], capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError("node eval failed: " +
                           proc.stderr.decode("utf-8", "ignore").strip()[:200])
    return json.loads(proc.stdout.decode("utf-8", "ignore"))


def find_bookinfo(nuxt):
    """Walk the payload for the first dict that carries freeContents."""
    stack = [nuxt]
    while stack:
        cur = stack.pop()
        if isinstance(cur, dict):
            if isinstance(cur.get("freeContents"), list):
                return cur
            stack.extend(cur.values())
        elif isinstance(cur, list):
            stack.extend(cur)
    return None


def chapters_text(info):
    parts = []
    for idx, ch in enumerate(info.get("freeContents") or [], 1):
        body = (ch.get("content") or "").strip()
        if not body:
            continue
        name = (ch.get("chapterName") or f"Chapter {idx}").strip()
        parts.append(f"## {name}\n\n{body}")
    return "\n\n".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    args = ap.parse_args()
    only = {s.strip() for s in args.only.split(",") if s.strip()}

    if not Path(NODE).exists():
        print(f"[FATAL] node not found at {NODE}; cannot evaluate __NUXT__")
        return 2

    OUT.mkdir(parents=True, exist_ok=True)
    entries = load_entries()
    rows, fails = [], 0

    for e in entries:
        slug = e.get("slug") or ""
        url = (e.get("promo_url") or "").strip()
        if not slug or not url:
            continue
        if only and slug not in only:
            continue
        try:
            nuxt = extract_nuxt(fetch_html(url))
            info = find_bookinfo(nuxt)
            if not info:
                raise RuntimeError("no bookinfo.freeContents in __NUXT__ payload")
            text = chapters_text(info)
            if not text:
                raise RuntimeError("freeContents present but all chapters empty")
            words = len(text.split())
            (OUT / f"{slug}.txt").write_text(text + "\n", encoding="utf-8")
            rows.append((slug, len(info.get("freeContents") or []), words, "OK"))
        except Exception as exc:  # noqa: BLE001 - report, keep going
            fails += 1
            rows.append((slug, 0, 0, f"FAIL {exc}"))

    for slug, nchap, words, status in rows:
        print(f"{status:<6} {slug:<48} chapters={nchap:<3} words={words}")
    ok = sum(1 for r in rows if r[3] == "OK")
    print(f"\ntotal={len(rows)} ok={ok} fail={fails} -> {OUT}")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
