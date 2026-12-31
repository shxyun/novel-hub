# NovelCompass — story landing page (en)

Static, zero-dependency generator for **novel.shenlijun.cn**.
The site publishes the opening chapters of one story, then routes readers to the
Goodnovel app with a promo code. The code is the only attribution mechanism.

## Build

```bash
python3 build.py --lang en
# output -> dist/en
```

## Structure

```
build.py                 generator (no third-party packages)
config/en.json           site name, domain, promo code + download link
data/story.en.json       story title, hook, chapters
dist/en/                 build output (git-ignored, deployed by Actions)
.github/workflows/       GitHub Pages deploy on push to main
```

## Rules for this site

- Never write a phone number, account ID or personal contact into any file here.
- The download link is for install only; the promo code must be shown on every page.
- No income claims, no fake ratings, no copied third-party copy.

## Copyright

All story text, chapter files and cover artwork in this repository are
© 2026 Victory Hart. All rights reserved.

The text is published for reading on novel.shenlijun.cn only. No part of it may be
copied, republished, redistributed, scraped, or used to train machine-learning
models without prior written permission.

This repository is public because GitHub Pages (free tier) requires a public source
repository. The story text being readable here is a consequence of that
architecture, not a licence to reuse it. See `COLLAB.md` §23 for the decision record.
