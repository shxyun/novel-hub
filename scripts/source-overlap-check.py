#!/usr/bin/env python3
"""Source-overlap guard.

Compares each rendered story (data/story.<slug>.en.json) against the original
platform text kept locally in assets/sources/<slug>.txt, and flags verbatim
reuse.

assets/sources/ is git-ignored on purpose: the original texts belong to the
platform and must never be committed or published.

Verdicts
  FAIL  any 8-word verbatim run, or any 10-word run  -> blocked (exit 1)
  WARN  6-word run count > 3, or a >=12-word sentence pair >= 0.92
  OK    otherwise
Missing source text is reported as SKIP, never as OK.

Usage
  python3 scripts/source-overlap-check.py            # report
  python3 scripts/source-overlap-check.py --strict   # exit 1 on FAIL
"""
import argparse
import difflib
import json
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT, "assets", "sources")
DATA = os.path.join(ROOT, "data")

RUN_FAIL = 8
RUN_FAIL2 = 10
RUN_WARN = 6
RUN_WARN_COUNT = 3
SENT_WARN = 0.92
SENT_MIN_WORDS = 12


def words(text):
    text = text.lower().replace("\u2014", " ").replace("-", " ")
    return re.sub(r"[^a-z0-9' ]+", " ", text).split()


def sentences(text):
    flat = text.replace("\n", " ")
    parts = re.split(r'(?<=[.!?"])\s+', flat)
    return [p.strip() for p in parts if len(p.strip().split()) >= 5]


def runs(ws, n):
    return {" ".join(ws[i:i + n]) for i in range(len(ws) - n + 1)}


def longest_common(src_ws, tgt_joined):
    best, best_text = 0, ""
    for i in range(len(src_ws)):
        for n in range(best + 1, min(40, len(src_ws) - i + 1)):
            if " ".join(src_ws[i:i + n]) in tgt_joined:
                best = n
            else:
                break
        if best:
            best_text = " ".join(src_ws[i:i + best]) if best else ""
    return best, best_text


def story_text(payload):
    hook = payload.get("hook", "")
    body = [p for c in payload.get("chapters", []) for p in c.get("paragraphs", [])]
    return hook + "\n\n" + "\n\n".join(body)


def check_one(src_path, story_path):
    src = open(src_path, encoding="utf-8").read()
    lines = src.split("\n")
    if lines and lines[0].startswith("SLUG:"):
        src = "\n".join(lines[1:])
    payload = json.load(open(story_path, encoding="utf-8"))
    tgt = story_text(payload)

    sw, tw = words(src), words(tgt)
    if not sw or not tw:
        return {"verdict": "SKIP", "note": "empty text", "src_words": len(sw), "tgt_words": len(tw)}

    joined = " ".join(tw)
    hit6 = len(runs(sw, RUN_WARN) & runs(tw, RUN_WARN))
    hit8 = len(runs(sw, RUN_FAIL) & runs(tw, RUN_FAIL))
    hit10 = len(runs(sw, RUN_FAIL2) & runs(tw, RUN_FAIL2))
    lc_len, lc_text = longest_common(sw, joined)

    ss, ts = sentences(src), sentences(tgt)
    worst = (0.0, "", "")
    long_dup = 0
    for a in ss:
        for b in ts:
            r = difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()
            if r > worst[0]:
                worst = (r, a, b)
            if (r >= SENT_WARN and len(a.split()) >= SENT_MIN_WORDS
                    and len(b.split()) >= SENT_MIN_WORDS):
                long_dup += 1

    if hit8 or hit10:
        verdict = "FAIL"
    elif hit6 > RUN_WARN_COUNT or long_dup:
        verdict = "WARN"
    else:
        verdict = "OK"

    return {
        "verdict": verdict,
        "src_words": len(sw),
        "tgt_words": len(tw),
        "hit6": hit6,
        "hit8": hit8,
        "hit10": hit10,
        "longest": lc_len,
        "longest_text": lc_text[:70],
        "sent_max": worst[0],
        "sent_src": worst[1][:110],
        "sent_tgt": worst[2][:110],
        "long_dup": long_dup,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true", help="exit 1 when any source FAILs")
    ap.add_argument("--verbose", action="store_true", help="print the worst sentence pair")
    args = ap.parse_args()

    stories = sorted(glob.glob(os.path.join(DATA, "story.*.en.json")))
    if not stories:
        print("  no stories found")
        return 0

    width = max(len(os.path.basename(s)) for s in stories)
    header = f"  {'story file':{width}s}  {'src':>5s} {'tgt':>5s} {'6w':>3s} {'8w':>3s} {'10w':>4s} {'run':>4s} {'sent':>5s}  verdict"
    print(header)
    failed, warned, skipped, ok = [], [], [], []

    for sp in stories:
        slug = os.path.basename(sp)[len("story."):-len(".en.json")]
        src_path = os.path.join(SRC_DIR, slug + ".txt")
        name = os.path.basename(sp)
        if not os.path.exists(src_path):
            print(f"  {name:{width}s}  {'-':>5s} {'-':>5s} {'-':>3s} {'-':>3s} {'-':>4s} {'-':>4s} {'-':>5s}  SKIP (no assets/sources/{slug}.txt)")
            skipped.append(slug)
            continue
        r = check_one(src_path, sp)
        if r["verdict"] == "SKIP":
            print(f"  {name:{width}s}  SKIP ({r.get('note')})")
            skipped.append(slug)
            continue
        print(f"  {name:{width}s}  {r['src_words']:5d} {r['tgt_words']:5d} {r['hit6']:3d} {r['hit8']:3d} "
              f"{r['hit10']:4d} {r['longest']:4d} {r['sent_max']:5.2f}  {r['verdict']}")
        if r["verdict"] == "FAIL":
            failed.append((slug, r))
        elif r["verdict"] == "WARN":
            warned.append((slug, r))
        else:
            ok.append(slug)

    print(f"\n  OK {len(ok)} / WARN {len(warned)} / FAIL {len(failed)} / SKIP {len(skipped)}")

    for slug, r in failed:
        print(f"  FAIL {slug}: {r['hit8']} x 8-word run, {r['hit10']} x 10-word run, longest run {r['longest']} words")
        if r["longest_text"]:
            print(f"        longest: \"{r['longest_text']}\"")
    for slug, r in warned:
        print(f"  WARN {slug}: 6-word runs {r['hit6']}, long near-duplicate sentences {r['long_dup']}, sent max {r['sent_max']:.2f}")
        if args.verbose and r.get("sent_src"):
            print(f"        SRC: {r['sent_src']}")
            print(f"        TGT: {r['sent_tgt']}")

    if skipped:
        print(f"  NOTE {len(skipped)} story(ies) have no local source text and were not verified.")

    if failed:
        print("\n  Verbatim reuse detected. Rewrite before commit.")
        return 1 if args.strict else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
