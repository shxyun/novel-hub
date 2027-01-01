#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate [3]: every promo code rendered on a book page must match promo-map.json.

Rules (COLLAB §27.3):
  - page has code card -> promo-map entry must exist, code non-empty, and match verbatim
  - page has code card but no entry / empty code -> FAIL
  - page has no code card but entry code non-empty -> FAIL (missing render)
  - page has no code card and entry code empty (original) -> PASS
  - multiple codes on one page -> check every occurrence
"""
import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DIST = BASE / "dist" / "en" / "book"
PROMO = json.loads((BASE / "data" / "promo-map.json").read_text(encoding="utf-8"))
BY_SLUG = {b["slug"]: b for b in PROMO.get("books", [])}

SPAN = re.compile(r'class="code js-promo-code">([^<]*)<')
COPY = re.compile(r'data-copy="([^"]*)"')

fails, checked = [], 0
for page in sorted(DIST.glob("*/index.html")):
    slug = page.parent.name
    html = page.read_text(encoding="utf-8")
    codes = [c.strip() for c in SPAN.findall(html)]
    copies = [c.strip() for c in COPY.findall(html)]
    found = [c for c in codes + copies if c]
    entry = BY_SLUG.get(slug)
    checked += 1

    if found:
        if entry is None:
            fails.append(f"{slug}: page renders code {found[0]!r} but promo-map has no entry")
            continue
        want = (entry.get("code") or "").strip()
        if not want:
            fails.append(f"{slug}: page renders code {found[0]!r} but promo-map code is empty")
            continue
        bad = sorted({c for c in found if c != want})
        if bad:
            fails.append(f"{slug}: page code(s) {bad} != promo-map code {want!r}")
    else:
        if entry is not None and (entry.get("code") or "").strip():
            fails.append(f"{slug}: no code on page but promo-map code is {entry['code']!r}")

print(f"  book pages checked: {checked}")
if fails:
    print(f"  FAIL: {len(fails)} mismatch(es)")
    for f in fails:
        print("    - " + f)
    sys.exit(1)
print("  OK: every rendered code matches promo-map.json")