#!/usr/bin/env bash
# Deploy a new version of the French Zusatztexte (zip from the other conversation: francais-zusatz/public/).
#
#   ./update.sh --test [zip]   update ONLY the test copy: jadnohra.com/tutor/2026-francais-zusatz-test/
#   ./update.sh [zip]          update the real site AND the test copy
#
# zip defaults to ~/Downloads/francais-zusatz.zip. Audio: python3 make_audio.py (reads audio-src/*.csv);
# this script copies the zip's audio list there first and reports missing audio files.
set -euo pipefail
cd "$(dirname "$0")"
MODE=all
if [ "${1:-}" = "--test" ]; then MODE=test; shift; fi
SRC="${1:-$HOME/Downloads/francais-zusatz.zip}"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
unzip -q "$SRC" -d "$TMP"
PUB=$(dirname "$(find "$TMP" -path '*/public/lumieres/index.html' -not -path '*__MACOSX*' | head -1)")/..
[ -f "$PUB/index.html" ] || { echo "No public/ with lumieres/ found in $SRC"; exit 1; }
cp "$PUB/audio/audio-liste-zusatz.csv" audio-src/
build() {  # $1 = folder name under /tutor/, $2 = test flag
  local base="/tutor/$1" out="public/tutor/$1"
  mkdir -p "$out"
  sed 's|<head>|<head><meta name="robots" content="noindex, nofollow">|' "$PUB/index.html" > "$out/index.html"
  [ -n "$2" ] && sed -i '' -e 's|<title>|<title>TEST · |' -e 's|</body>|<div style="position:fixed;left:8px;bottom:8px;background:#cf1f2c;color:#fff;font:700 13px sans-serif;padding:4px 10px;border-radius:999px">TEST</div></body>|' "$out/index.html"
  for t in lumieres guignol canuts musee fallen eltern; do
    mkdir -p "$out/$t"; python3 -I patch_page.py "$PUB/$t/index.html" "$out/$t/index.html" "$base" $2
  done
}
build 2026-francais-zusatz-test test
[ "$MODE" = all ] && build 2026-francais-zusatz ""
python3 -I - <<'PY'
import csv, os
rows = list(csv.DictReader(open("audio-src/audio-liste-zusatz.csv", encoding="utf-8-sig"), delimiter=";"))
miss = [r["datei"] for r in rows if not os.path.exists("public/tutor/2026-francais-zusatz/audio/" + r["datei"])]
print(f"audio: {len(rows) - len(miss)} of {len(rows)} files present" + (" (run python3 make_audio.py): " + ", ".join(miss[:8]) if miss else ""))
PY
wrangler deploy
echo "Test: https://jadnohra.com/tutor/2026-francais-zusatz-test/"
[ "$MODE" = all ] && echo "Live: https://jadnohra.com/tutor/2026-francais-zusatz/" || echo "Live site unchanged."
