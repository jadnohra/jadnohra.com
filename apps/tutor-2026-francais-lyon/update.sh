#!/usr/bin/env bash
# Deploy a new version of the French workbook (zip from the other conversation: terme-site/public/francais/).
#
#   ./update.sh --test [zip]   update ONLY the test copy: jadnohra.com/tutor/2026-francais-lyon-test/
#   ./update.sh [zip]          update the real page AND the test copy
#
# zip defaults to ~/Downloads/french-site.zip (or pass a path to an index.html).
# Audio lives once in public/tutor/2026-francais-lyon/audio/ (make_audio.py); the Worker serves it
# for the test and v2 paths too. My own version is at /tutor/2026-francais-lyon-v2/ (not touched here).
set -euo pipefail
cd "$(dirname "$0")"
MODE=all
if [ "${1:-}" = "--test" ]; then MODE=test; shift; fi
SRC="${1:-$HOME/Downloads/french-site.zip}"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
case "$SRC" in
  *.zip) unzip -q "$SRC" -d "$TMP"; HTML=$(find "$TMP" -path '*/public/francais/index.html' -not -path '*__MACOSX*' | head -1)
         LIST=$(dirname "${HTML:-x}")/audio;;
  *)     HTML="$SRC"; LIST="";;
esac
[ -f "${HTML:-}" ] || { echo "No public/francais/index.html found in $SRC"; exit 1; }
mkdir -p public/tutor/2026-francais-lyon public/tutor/2026-francais-lyon-test
python3 -I patch_page.py "$HTML" public/tutor/2026-francais-lyon-test/index.html /tutor/2026-francais-lyon-test test
[ "$MODE" = all ] && python3 -I patch_page.py "$HTML" public/tutor/2026-francais-lyon/index.html /tutor/2026-francais-lyon
# the zip's audio list (the page's parent page reads it); audio files themselves come from make_audio.py
if [ -n "$LIST" ] && [ -f "$LIST/audio-liste-lyon.json" ]; then
  cp "$LIST"/audio-liste-lyon.json "$LIST"/audio-liste-lyon.csv public/tutor/2026-francais-lyon/audio/
  python3 -I - "$LIST/audio-liste-lyon.json" public/tutor/2026-francais-lyon/audio <<'PY'
import json, os, sys
want = json.load(open(sys.argv[1], encoding="utf-8"))
missing = [w["datei"] for w in want if not os.path.exists(os.path.join(sys.argv[2], w["datei"]))]
print(f"audio: {len(want) - len(missing)} of {len(want)} files present" + (": MISSING " + ", ".join(missing[:10]) if missing else ""))
PY
fi
wrangler deploy
echo "Test: https://jadnohra.com/tutor/2026-francais-lyon-test/"
[ "$MODE" = all ] && echo "Live: https://jadnohra.com/tutor/2026-francais-lyon/" || echo "Live page unchanged."
