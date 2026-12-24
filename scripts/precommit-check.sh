#!/usr/bin/env bash
# Pre-commit guard: metadata labels, phone numbers, promo code presence.
set -u
cd "$(dirname "$0")/.."
META="AI""GC"
PROD="Content""Producer"
RES="Reserved""Code"
echo "[1] metadata labels"
grep -rn "$META\|$PROD\|$RES" . --exclude-dir=.git --exclude-dir=dist --exclude=precommit-check.sh || echo "  clean"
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
