"""Patch the workbook page from terme-site.zip for jadnohra.com.

usage: patch_page.py <source index.html> <output index.html> <base path> [test]
  base path: e.g. /tutor/2026-francais-zusatz  or  /tutor/2026-francais-zusatz-test
  test:      give the page its own browser storage and a TEST badge, so trying it
             never touches the real progress.
"""
import sys
src, out, base = sys.argv[1], sys.argv[2], sys.argv[3]
test = len(sys.argv) > 4 and sys.argv[4] == "test"
s = open(src, encoding="utf-8").read()
n = s.count("'/api/state'")
s = s.replace("'/api/state'", "'" + base + "/api/state'")
s = s.replace("placeholder=\"/api/state\"", "placeholder=\"" + base + "/api/state\"")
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
# Test copy: separate browser storage (same domain as the real page) and a visible badge.
if test:
    hit = 0
    for k in ("terme-state-v1", "terme-cloud-v1", "terme-view", "fr-slow"):
        if "'" + k + "'" in s: hit += 1
        s = s.replace("'" + k + "'", "'" + k + "-test'")
    if "APP + '-state-v1'" in s:               # French page: KEY = APP + '-state-v1'
        s = s.replace("APP + '-state-v1'", "APP + '-state-v1-test'"); hit += 1
    if not hit: print("warning: no browser storage keys found to separate for the test copy")
    s = s.replace("<title>", "<title>TEST · ", 1)
    s = s.replace("</body>", '<div style="position:fixed;left:8px;bottom:8px;z-index:99;background:#cf1f2c;color:#fff;'
                  'font:700 13px Lexend,sans-serif;padding:4px 10px;border-radius:999px;pointer-events:none">TEST</div></body>', 1)
if n == 0: sys.exit("warning: '/api/state' not found in page; check the API URL")
open(out, "w", encoding="utf-8").write(s)
print(f"built {out} ({'test' if test else 'live'}, {n} API URL)")
