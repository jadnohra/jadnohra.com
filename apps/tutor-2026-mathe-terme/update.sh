#!/usr/bin/env bash
# Deploy a new version of the workbook.
#
#   ./update.sh --test [zip]   update ONLY the test copy: jadnohra.com/tutor/2026-mathe-terme-test/
#   ./update.sh [zip]          update the real page AND the test copy
#
# zip defaults to ~/Downloads/terme-site.zip (or pass a path to an index.html).
# The test copy keeps its own progress (server and browser), so trying it never touches the real one.
# Progress in KV is untouched by updates; it is keyed by page titles.
set -euo pipefail
cd "$(dirname "$0")"
MODE=all
if [ "${1:-}" = "--test" ]; then MODE=test; shift; fi
SRC="${1:-$HOME/Downloads/terme-site.zip}"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
case "$SRC" in
  *.zip) unzip -q "$SRC" -d "$TMP"; HTML=$(find "$TMP" -path '*/public/index.html' -not -path '*__MACOSX*' | head -1);;
  *)     HTML="$SRC";;
esac
[ -f "${HTML:-}" ] || { echo "No public/index.html found in $SRC"; exit 1; }
mkdir -p public/tutor/2026-mathe-terme public/tutor/2026-mathe-terme-test
python3 -I ../shared/patch_page.py "$HTML" public/tutor/2026-mathe-terme-test/index.html /tutor/2026-mathe-terme-test test
[ "$MODE" = all ] && python3 -I ../shared/patch_page.py "$HTML" public/tutor/2026-mathe-terme/index.html /tutor/2026-mathe-terme
wrangler deploy
echo "Test: https://jadnohra.com/tutor/2026-mathe-terme-test/"
[ "$MODE" = all ] && echo "Live: https://jadnohra.com/tutor/2026-mathe-terme/" || echo "Live page unchanged."
