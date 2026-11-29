"""Patch the workbook page from terme-site.zip for jadnohra.com.

usage: patch_page.py <source index.html> <output index.html> <base path> [test]
       patch_page.py --picker-only <source.html> <output.html>   (start pages: only the name picker)
  base path: e.g. /tutor/2026-mathe-terme  or  /tutor/2026-francais-lyon-test

Shared by all tutor sites (math, French, Zusatz). Each person's progress is stored apart: the page asks
"Wer bist du?" once per device (shared/user_picker.html, cookie) and saves as that user on the server and
under its own browser key. Progress saved before names existed (user "default") belongs to Emy.
  test:      give the page its own browser storage and a TEST badge, so trying it
             never touches the real progress.
"""
import pathlib, re, sys
PICKER = (pathlib.Path(__file__).parent / "user_picker.html").read_text(encoding="utf-8")

def add_picker(s):
    if "<!-- tutor profile" in s: return s
    return s.replace("<head>", "<head>\n" + PICKER, 1)

if sys.argv[1] == "--picker-only":
    page = open(sys.argv[2], encoding="utf-8").read()
    if '<meta name="robots"' not in page:
        page = page.replace("<head>", '<head><meta name="robots" content="noindex, nofollow">', 1)
    open(sys.argv[3], "w", encoding="utf-8").write(add_picker(page))
    sys.exit(0)

src, out, base = sys.argv[1], sys.argv[2], sys.argv[3]
test = len(sys.argv) > 4 and sys.argv[4] == "test"
s = open(src, encoding="utf-8").read()
n = s.count("'/api/state'")
s = s.replace("'/api/state'", "'" + base + "/api/state'")
s = s.replace("placeholder=\"/api/state\"", "placeholder=\"" + base + "/api/state\"")
if '<meta name="robots"' not in s:
    s = s.replace("<head>", '<head><meta name="robots" content="noindex, nofollow">', 1)
# No settings: always save to the server as the person chosen in the name picker (the browser keeps a local copy too),
# and hide the cloud button and its dialog.
auto = "let cloud = window.TUTOR_USER ? {user: window.TUTOR_USER, code: 'open', url: ''} : null;"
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
# Per person: browser key gets "@<user>"; Emy also takes over what was saved on this device before names existed.
# Looking at someone else's progress (TUTOR_READONLY): start from their server record only, keep local scribbles
# under a throwaway key, and never send anything to the server.
s, k = re.subn(r"const KEY = ([^,;]+), CKEY",
              r"const KEY0 = \1, KEY = KEY0 + '@' + (window.TUTOR_USER || 'nobody') + (window.TUTOR_READONLY ? '@look' : ''), CKEY", s, count=1)
init = "let st = Object.assign(blank(), readLS(KEY) || {});"
push = "async function push(tries) {"
if not k or init not in s or push not in s:
    print("warning: per-user storage patch did not apply")
s = s.replace(init, "let st = Object.assign(blank(), (window.TUTOR_READONLY ? null : readLS(KEY) || (window.TUTOR_USER === 'emy' ? readLS(KEY0) : null)) || {});", 1)
s = s.replace(push, push + " if (window.TUTOR_READONLY) return;", 1)
s = add_picker(s)
if n == 0: sys.exit("warning: '/api/state' not found in page; check the API URL")
open(out, "w", encoding="utf-8").write(s)
print(f"built {out} ({'test' if test else 'live'}, {n} API URL)")
