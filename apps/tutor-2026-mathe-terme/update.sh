#!/usr/bin/env bash
# Deploy a new version of the workbook.
#   ./update.sh ~/Downloads/terme-site.zip     (zip containing terme-site/public/index.html)
#   ./update.sh path/to/index.html
# Progress in KV is untouched; it is keyed by page titles.
set -euo pipefail
cd "$(dirname "$0")"
SRC="${1:-$HOME/Downloads/terme-site.zip}"
OUT=public/tutor/2026-mathe-terme/index.html
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
case "$SRC" in
  *.zip) unzip -q "$SRC" -d "$TMP"; HTML=$(find "$TMP" -path '*/public/index.html' -not -path '*__MACOSX*' | head -1);;
  *)     HTML="$SRC";;
esac
[ -f "${HTML:-}" ] || { echo "No public/index.html found in $SRC"; exit 1; }
# The page calls /api/state by default; point it at this subpath and keep it out of search engines.
python3 -I - "$HTML" "$OUT" <<'PY'
import sys
s = open(sys.argv[1], encoding="utf-8").read()
n = s.count("'/api/state'")
s = s.replace("'/api/state'", "'/tutor/2026-mathe-terme/api/state'")
s = s.replace("placeholder=\"/api/state\"", "placeholder=\"/tutor/2026-mathe-terme/api/state\"")
if '<meta name="robots"' not in s:
    s = s.replace("<head>", '<head><meta name="robots" content="noindex, nofollow">', 1)
# No settings: always save to the server as learner "default" (the browser keeps a local copy too),
# and hide the cloud button and its dialog.
auto = "let cloud = {user: 'default', code: 'open', url: ''};"
s = s.replace("</style></head>", "#cbtn,#cloud{display:none!important}</style></head>", 1)
if "let cloud = readLS(CKEY);" in s:
    s = s.replace("let cloud = readLS(CKEY);", auto, 1)
else:
    print("warning: could not enable auto-connect; cloud sync must be connected by hand")
# "Gesehen" dot: tap it in the Karte/list to remove it (stored as {on:false, ts}, newest wins in the merge).
for old, new in [
    ("const dOn = k => !!(st.done[k] && st.done[k].on);",
     "const dOn = k => !!(st.done[k] && st.done[k].on);\nconst sOn = k => !!(st.seen[k] && st.seen[k].on !== false);"),
    ("if (!st.seen[keyOf(i)]) st.seen[keyOf(i)] = {ts: now()};", "if (!sOn(keyOf(i))) st.seen[keyOf(i)] = {ts: now()};"),
    ("c.classList.toggle('seen', !!st.seen[k]);", "c.classList.toggle('seen', sOn(k));"),
    ("if (st.seen[s.dataset.key]) seen++;", "if (sOn(s.dataset.key)) seen++;"),
    ("ok = !st.seen[k];", "ok = !sOn(k);"),
    ("if (cloud) sync();\n}\n</script>",
     "karte.addEventListener('click', e => { const d = e.target.closest('.cse'); if (!d) return; const c = d.closest('[data-key]');\n"
     "  if (!c || !sOn(c.dataset.key)) return; e.preventDefault(); e.stopPropagation();\n"
     "  st.seen[c.dataset.key] = {on: false, ts: now()}; changed(); paintCards(); filterCards(); }, true);\n"
     "if (cloud) sync();\n}\n</script>"),
    ("</style></head>", ".seen .cse{cursor:pointer;padding:6px 10px;margin:-6px -4px}</style></head>"),
    # reopening the last page in the background at startup must not mark it seen
    ("else show(st.pos && st.pos.i ? st.pos.i : 0, true);",
     "else { const i0 = st.pos && st.pos.i ? st.pos.i : 0, k0 = keyOf(i0), s0 = st.seen[k0];\n"
     "  show(i0, true); if (s0) st.seen[k0] = s0; else delete st.seen[k0]; paintCards(); }"),

]:
    if old in s: s = s.replace(old, new, 1)
    else: print("warning: seen-dot patch did not apply:", old[:50])
s = s.replace('<span class="cse" title="gesehen">', '<span class="cse" title="Gesehen (antippen zum Entfernen)">')
s = s.replace('<span class="cse">', '<span class="cse" title="Gesehen (antippen zum Entfernen)">')

# Always start on the Karte in list view (unless the URL points at a page, like #s5).
start = "if (cloud) sync();\n}\n</script>"
if start in s:
    s = s.replace(start, "if (!/^#s\\d+$/.test(location.hash)) { setView('liste'); openKarte(); }\n" + start, 1)
else:
    print("warning: could not set the Karte list as the start page")
if n == 0: sys.exit("warning: '/api/state' not found in page; check the API URL")
open(sys.argv[2], "w", encoding="utf-8").write(s)
print(f"patched {n} API URL(s)")
PY
wrangler deploy
echo "Live: https://jadnohra.com/tutor/2026-mathe-terme/"
