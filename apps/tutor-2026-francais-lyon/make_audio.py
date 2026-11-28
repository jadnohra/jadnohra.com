"""Generate the French audio for "Une sortie à Lyon" (voice: Denise, Microsoft neural, via edge-tts).

Sources:
  audio-src/manifest.txt  every clip: file | kind | French | German (German is a caption, never spoken)
  audio-src/story.json    the story by paragraph, for the extra clips lyon/title, lyon/p1..p5, lyon/all
Output (public/tutor/2026-francais-lyon/audio/):
  lyon/<file>.mp3 and lyon/<file>-slow.mp3 for every clip, each with a .json of word timings
  ([[start_ms, end_ms, word], ...]), and index.json (all clips with texts).
Only clips whose text changed are regenerated, so rerunning is cheap.

usage: python3 make_audio.py
"""
import concurrent.futures as cf, hashlib, json, os, pathlib, re, subprocess, sys

VOICE = "fr-FR-DeniseNeural"
SLOW = "-30%"
# the edge-tts tool's own python (uv tool install edge-tts); tts_words.py also saves word timings
PY = os.path.expanduser("~/.local/share/uv/tools/edge-tts/bin/python")
HELPER = str(pathlib.Path(__file__).parent / "tts_words.py")
ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "public/tutor/2026-francais-lyon/audio"
KINDS = {"S": "Satz", "W": "Wort", "A": "Ausdruck", "HF": "Hörfrage (Frage)", "HA": "Hörfrage (Antwort)",
         "DF": "Detailfrage (Frage)", "DA": "Detailfrage (Antwort)", "VF": "Vrai ou faux",
         "VOC": "Vokabel (Buch)", "H": "Hören: was man nicht hört", "T": "Text",
         "WHO": "Wer sagt das?"}
# single words that a speech engine misreads when they stand alone
SAY_AS = {"y": "i", "n'y": "ni", "est": "ai"}

def clips():
    for line in (ROOT / "audio-src/manifest.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"): continue
        f, k, fr, de = line.split("|")
        yield {"file": "lyon/" + f, "kind": KINDS[k], "fr": fr, "de": de}
    story = json.loads((ROOT / "audio-src/story.json").read_text(encoding="utf-8"))
    yield {"file": "lyon/title", "kind": KINDS["T"], "fr": story["title"], "de": "Ein Ausflug nach Lyon"}
    for p, sents in enumerate(story["paragraphs"], 1):
        yield {"file": f"lyon/p{p}", "kind": KINDS["T"], "fr": " ".join(sents), "de": f"Absatz {p}"}
    yield {"file": "lyon/all", "kind": KINDS["T"], "de": "Der ganze Text",
           "fr": story["title"] + ". " + " ".join(" ".join(s) for s in story["paragraphs"])}

def speakable(t):
    t = SAY_AS.get(t.strip(), t)
    t = re.sub(r"\s*[«»]\s*", " ", t)
    t = t.replace("…", "").replace(" / ", ", ").replace("qn/qc", "quelqu'un ou quelque chose")
    t = re.sub(r"\bqc\b", "quelque chose", t); t = re.sub(r"\bqn\b", "quelqu'un", t)
    return re.sub(r"\s+", " ", t).strip()

def render(job):
    path, text, rate = job
    path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [PY, HELPER, VOICE, rate, speakable(text), str(path)]
    err = ""
    for _ in range(3):
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0 and path.exists() and path.stat().st_size > 1000 and path.with_suffix(".json").exists(): return None
        err = r.stderr.strip()[-200:]
    return f"{path.relative_to(OUT)}: {err}"

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cache_f = OUT / ".hashes.json"
    cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}
    index, jobs, seen = [], [], set()
    for c in clips():
        if c["file"] in seen: sys.exit("duplicate file " + c["file"])
        seen.add(c["file"]); index.append(c)
        for suffix, rate in (("", "+0%"), ("-slow", SLOW)):
            path = OUT / f"{c['file']}{suffix}.mp3"
            h = hashlib.sha1(f"v2-words|{VOICE}|{rate}|{speakable(c['fr'])}".encode()).hexdigest()
            key = str(path.relative_to(OUT))
            if cache.get(key) != h or not path.exists():
                jobs.append((path, c["fr"], rate)); cache[key] = h
    with cf.ThreadPoolExecutor(8) as ex:
        errors = [e for e in ex.map(render, jobs) if e]
    for e in errors:
        print("FAILED", e); cache.pop(e.split(":")[0], None)
    cache_f.write_text(json.dumps(cache, indent=0))
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(index)} clips ({2*len(index)} files), {len(jobs) - len(errors)} generated now, {len(errors)} failed")

main()
