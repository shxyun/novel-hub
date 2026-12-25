#!/usr/bin/env bash
# Pre-commit guard: metadata labels, phone numbers, promo code presence.
set -u
cd "$(dirname "$0")/.."
META="AI""GC"
PROD="Content""Producer"
RES="Reserved""Code"
echo "[1] metadata labels"
grep -rn "$META\|$PROD\|$RES" . --exclude-dir=.git --exclude-dir=dist --exclude-dir=sources --exclude=precommit-check.sh || echo "  clean"
echo "[2] phone numbers"
grep -rnE "1[3-9][0-9]{9}" . --exclude-dir=.git --exclude-dir=dist \
  | grep -vE 'platform_book_id|aicover/' || echo "  clean"
echo "[2b] phone numbers in build output"
grep -rnE "1[3-9][0-9]{9}" dist 2>/dev/null | grep -vE 'aicover/' || echo "  clean"
echo "[3] promo code in build output"
PAGE="dist/en/book/i-went-blind-so-she-could-shine/index.html"
if [ -f "$PAGE" ]; then
  n=$(grep -c "G19088" "$PAGE" || true)
  echo "  book page code hits: ${n:-0}"
  [ "${n:-0}" -ge 1 ] || echo "  WARN: code missing on book page"
else
  echo "  build not found"
fi
echo "[4] spoken audio disclosure (Chinese)"
FAILED=0
if command -v python3 >/dev/null 2>&1; then
  python3 scripts/audio-disclosure-check.py || FAILED=1
else
  echo "  WARN: python3 missing, skipped"
fi
if [ "$FAILED" -ne 0 ]; then
  echo "  FAIL: Chinese AI-generated spoken disclosure detected (or check error). Strip it before commit."
  exit 1
fi
echo "[5] source overlap (verbatim reuse vs original platform text)"
if command -v python3 >/dev/null 2>&1; then
  python3 scripts/source-overlap-check.py --strict || {
    echo "  FAIL: verbatim reuse of source text detected. Rewrite before commit."
    exit 1
  }
else
  echo "  WARN: python3 missing, skipped"
fi
