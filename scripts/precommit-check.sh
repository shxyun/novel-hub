#!/usr/bin/env bash
# Pre-commit guard: metadata labels, phone numbers, promo code presence.
set -u
cd "$(dirname "$0")/.."
META="AI""GC"
PROD="Content""Producer"
RES="Reserved""Code"
echo "[1] metadata labels"
grep -rn "$META\|$PROD\|$RES" . --exclude-dir=.git --exclude-dir=dist --exclude-dir=sources \
  --exclude=precommit-check.sh --exclude=aigc-meta-check.py || echo "  clean"
echo "[2] phone numbers"
grep -rnE "1[3-9][0-9]{9}" . --exclude-dir=.git --exclude-dir=dist \
  | grep -vE 'platform_book_id|aicover/' || echo "  clean"
echo "[2b] phone numbers in build output"
grep -rnE "1[3-9][0-9]{9}" dist 2>/dev/null | grep -vE 'aicover/' || echo "  clean"
echo "[3] promo code in build output"
# Site is original-only since 2026-12-31: no book page may carry a platform code.
if [ -d dist/en/book ]; then
  n=$(grep -rl "G19088" dist/en/book 2>/dev/null | wc -l | tr -d " ")
  echo "  book pages carrying a promo code: ${n:-0}"
  [ "${n:-0}" -eq 0 ] || echo "  WARN: promo code still present on book pages"
else
  echo "  build not found"
fi
echo "[4] spoken audio: none on site (audio removed 2026-12-31)"
echo "[4b] image generative marks (exif / comment / xmp / raw bytes)"
if command -v python3 >/dev/null 2>&1; then
  python3 scripts/aigc-meta-check.py assets dist || {
    echo "  FAIL: an image carries a generative mark. Strip it before commit."
    exit 1
  }
else
  echo "  WARN: python3 missing, skipped"
fi
echo "[5] source overlap (verbatim reuse vs original platform text)"
if command -v python3 >/dev/null 2>&1; then
  # Backfill missing source text from the KOC promo pages, so new stories are
  # actually checked instead of silently skipped. Network failures never block.
  if [ "${SKIP_FETCH_SOURCES:-0}" != "1" ]; then
    python3 scripts/fetch-sources.py >/tmp/novel-hub-fetch-sources.log 2>&1 \
      || echo "  WARN: source auto-fetch incomplete (see /tmp/novel-hub-fetch-sources.log)"
  fi
  python3 scripts/source-overlap-check.py --strict || {
    echo "  FAIL: verbatim reuse of source text detected. Rewrite before commit."
    exit 1
  }
else
  echo "  WARN: python3 missing, skipped"
fi
