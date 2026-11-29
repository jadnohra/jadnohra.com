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
python3 -I ../shared/patch_page.py "$HTML" public/tutor/2026-francais-lyon-test/index.html /tutor/2026-francais-lyon-test test
[ "$MODE" = all ] && python3 -I ../shared/patch_page.py "$HTML" public/tutor/2026-francais-lyon/index.html /tutor/2026-francais-lyon
# the zip's audio list (CSV, older zips also JSON); audio files themselves come from make_audio.py.
# Also checks every audio file the page itself refers to (its word dictionary can name extra ones).
if [ -n "$LIST" ] && [ -f "$LIST/audio-liste-lyon.csv" ]; then
  cp "$LIST"/audio-liste-lyon.csv public/tutor/2026-francais-lyon/audio/
  [ -f "$LIST/audio-liste-lyon.json" ] && cp "$LIST"/audio-liste-lyon.json public/tutor/2026-francais-lyon/audio/
fi
python3 -I - "$HTML" public/tutor/2026-francais-lyon/audio <<'PY'
import csv, os, re, sys
page, audio = sys.argv[1], sys.argv[2]
want = set(re.findall(r"audio/(lyon/[^\"'\s<]+?\.mp3)", open(page, encoding="utf-8").read()))
lst = os.path.join(audio, "audio-liste-lyon.csv")
if os.path.exists(lst):
    want |= {r["datei"] for r in csv.DictReader(open(lst, encoding="utf-8-sig"), delimiter=";")}
missing = sorted(w for w in want if not os.path.exists(os.path.join(audio, w)))
print(f"audio: {len(want) - len(missing)} of {len(want)} files present" + (": MISSING " + ", ".join(missing[:10]) + " (add to audio-src/manifest.txt, run make_audio.py)" if missing else ""))
PY
wrangler deploy
echo "Test: https://jadnohra.com/tutor/2026-francais-lyon-test/"
[ "$MODE" = all ] && echo "Live: https://jadnohra.com/tutor/2026-francais-lyon/" || echo "Live page unchanged."
