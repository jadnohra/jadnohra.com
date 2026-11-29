"""Build the v2 French workbook from v2/content.py + v2/dict.json + v2/phrases.json + the audio index.

writes public/tutor/2026-francais-lyon-v2/index.html       (real page)
       public/tutor/2026-francais-lyon-v2-test/index.html  (test copy: own progress, TEST badge)
Checks that every clip a page uses has its audio file (normal + slow) and word timings.

usage: python3 v2/build.py      (after make_audio.py)
"""
import json, os, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "v2"))
import content  # noqa: E402

AUDIO = ROOT / "public/tutor/2026-francais-lyon/audio"
clips = {c["file"]: {"fr": c["fr"], "de": c["de"]} for c in json.loads((AUDIO / "index.json").read_text(encoding="utf-8"))}
dic = json.loads((ROOT / "v2/dict.json").read_text(encoding="utf-8"))
phrases = json.loads((ROOT / "v2/phrases.json").read_text(encoding="utf-8"))
note_by_clip = {p["a"]: p.get("note", "") for p in phrases.values()}

pages = content.pages()
used = set()
for p in pages:
    words = [p["title"]]
    for b in p["blocks"]:
        for key in ("clip", "q", "a"):
            if key in b: used.add(b[key]); words.append(clips.get(b[key], {}).get("fr", ""))
        if "n" in b: used.add(f"lyon/s{b['n']:02d}"); words.append(clips[f"lyon/s{b['n']:02d}"]["fr"])
        if "p" in b: used.add(f"lyon/p{b['p']}")
        for n in b.get("refs", []): used.add(f"lyon/s{n:02d}")
        used.update(re.findall(r"\[\[([^|\]]+)\|", b.get("html", "")))
        if b["type"] == "item" and note_by_clip.get(b["clip"]): b["note"] = note_by_clip[b["clip"]]
        if b.get("title"): words.append(b["title"])
    p["search"] = " ".join(words)
used.update(w["a"] for w in dic.values()); used.update(p["a"] for p in phrases.values())

problems = [c for c in sorted(used) if c not in clips]
for c in sorted(used):
    for suf in ("", "-slow"):
        for ext in (".mp3", ".json"):
            if not (AUDIO / f"{c}{suf}{ext}").exists(): problems.append(f"{c}{suf}{ext} missing")
if problems: sys.exit("build failed:\n  " + "\n  ".join(problems[:30]))

data = {"pages": pages, "clips": {k: clips[k] for k in sorted(used)}, "dict": dic, "phrases": phrases}
tpl = (ROOT / "v2/app.html").read_text(encoding="utf-8")
# "Wer bist du?" profile shared by all tutor sites (✎ own progress, 👁 look at others read-only)
tpl = tpl.replace("<head>", "<head>\n" + (ROOT.parent / "shared/user_picker.html").read_text(encoding="utf-8"), 1)
for name, test in (("2026-francais-lyon-v2", False), ("2026-francais-lyon-v2-test", True)):
    cfg = {"base": f"/tutor/{name}", "audio": "/tutor/2026-francais-lyon/audio/",
           "key": "fr-v2-test-state" if test else "fr-v2-state", "test": test}
    html = tpl.replace("/*CFG*/{}", json.dumps(cfg)).replace("/*DATA*/{}", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    if test: html = html.replace("<title>", "<title>TEST · ", 1)
    out = ROOT / f"public/tutor/{name}/index.html"
    out.parent.mkdir(parents=True, exist_ok=True); out.write_text(html, encoding="utf-8")
    print(f"built {out.relative_to(ROOT)} ({len(pages)} pages, {sum(len(p['blocks']) for p in pages)} blocks, {len(html)//1024} KB)")
