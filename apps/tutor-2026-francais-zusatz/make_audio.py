"""Generate the French audio for the Zusatztexte (voice: Denise, Microsoft neural, via edge-tts).

Source: audio-src/audio-liste-zusatz.csv (datei; text; art; text_fr; deutsch), from the zip.
Output: public/tutor/2026-francais-zusatz/audio/<datei> (+ word timings .json next to it).
Only normal speed: the pages slow down playback themselves. Only changed clips are regenerated.

usage: python3 make_audio.py
"""
import concurrent.futures as cf, csv, hashlib, json, os, pathlib, re, subprocess

VOICE = "fr-FR-DeniseNeural"
PY = os.path.expanduser("~/.local/share/uv/tools/edge-tts/bin/python")   # uv tool install edge-tts
ROOT = pathlib.Path(__file__).parent
HELPER = str(ROOT / "tts_words.py")
OUT = ROOT / "public/tutor/2026-francais-zusatz/audio"
SAY_AS = {"y": "i", "n'y": "ni", "est": "ai", "as": "a", "eu": "u"}    # single words a speech engine misreads alone

def speakable(t):
    t = SAY_AS.get(t.strip(), t)
    t = re.sub(r"\s*[«»]\s*", " ", t)
    t = t.replace("…", "").replace(" / ", ", ").replace("qn/qc", "quelqu'un ou quelque chose")
    t = re.sub(r"\bqc\b", "quelque chose", t); t = re.sub(r"\bqn\b", "quelqu'un", t)
    return re.sub(r"\s+", " ", t).strip()

def render(job):
    path, text = job
    path.parent.mkdir(parents=True, exist_ok=True)
    err = ""
    for _ in range(3):
        r = subprocess.run([PY, HELPER, VOICE, "+0%", speakable(text), str(path)], capture_output=True, text=True)
        if r.returncode == 0 and path.exists() and path.stat().st_size > 1000: return None
        err = r.stderr.strip()[-200:]
    return f"{path.relative_to(OUT)}: {err}"

def main():
    rows = list(csv.DictReader(open(ROOT / "audio-src/audio-liste-zusatz.csv", encoding="utf-8-sig"), delimiter=";"))
    cache_f = OUT / ".hashes.json"
    cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}
    jobs = []
    for r in rows:
        path = OUT / r["datei"]
        h = hashlib.sha1(f"{VOICE}|{speakable(r['text_fr'])}".encode()).hexdigest()
        if cache.get(r["datei"]) != h or not path.exists():
            jobs.append((path, r["text_fr"])); cache[r["datei"]] = h
    with cf.ThreadPoolExecutor(8) as ex:
        errors = [e for e in ex.map(render, jobs) if e]
    for e in errors:
        print("FAILED", e); cache.pop(e.split(":")[0], None)
    OUT.mkdir(parents=True, exist_ok=True); cache_f.write_text(json.dumps(cache, indent=0))
    print(f"{len(rows)} clips, {len(jobs) - len(errors)} generated now, {len(errors)} failed")

main()
