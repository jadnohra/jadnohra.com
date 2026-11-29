# Lyon mystérieux: Zusatztexte (French extra listening texts)

Unlisted, from `francais-zusatz.zip` (the other conversation). Progress saves automatically (learner `default`).

- Real site: https://jadnohra.com/tutor/2026-francais-zusatz/
- Test copy: https://jadnohra.com/tutor/2026-francais-zusatz-test/ (TEST badge, its own progress)

Start page plus lumieres/, guignol/, canuts/, musee/, fallen/, eltern/. Each text page gets the same patches as the
math workbook (../shared/patch_page.py: auto-save, no settings, start on the list, tap-to-unsee, test isolation).

Audio: 827 clips, voice Denise (edge-tts), normal speed only (the pages slow playback down themselves).
`python3 make_audio.py` reads `audio-src/audio-liste-zusatz.csv` and only regenerates what changed.

Update: `./update.sh --test ~/Downloads/francais-zusatz.zip` (test only) or `./update.sh ~/Downloads/francais-zusatz.zip`
(live + test). If the new zip lists new audio, run `python3 make_audio.py` and then update.sh again.

Worker (`src/worker.js`): audio with byte ranges for both paths, progress in KV under
`zusatz:<page>:<user>` / `zusatz-test:<page>:<user>` (namespace shared with the Lyon workbooks).
