# Une sortie à Lyon (French listening workbooks)

Unlisted pages on jadnohra.com; progress saves automatically to Workers KV (learner `default`), no settings.

| Site | URL | Source |
|---|---|---|
| Zip version | https://jadnohra.com/tutor/2026-francais-lyon/ | `french-site.zip` from the other conversation, via `update.sh` |
| … test copy | https://jadnohra.com/tutor/2026-francais-lyon-test/ | same |
| v2 (built here) | https://jadnohra.com/tutor/2026-francais-lyon-v2/ | `v2/` |
| … test copy | https://jadnohra.com/tutor/2026-francais-lyon-v2-test/ | same |

Test copies have a TEST badge and their own progress (server and browser).

## Audio (shared by all four)
Voice: Denise (Microsoft neural, `uv tool install edge-tts`). Every clip exists normal and `-slow`, each with
word timings (`.json`) for read-along highlighting. Edit `audio-src/manifest.txt` / `story.json`, then
`python3 make_audio.py` (only changed clips are regenerated). Files: `public/tutor/2026-francais-lyon/audio/`.

## Update the zip version
- `./update.sh --test ~/Downloads/french-site.zip`  test copy only
- `./update.sh ~/Downloads/french-site.zip`         live + test (also checks every expected audio file exists)

## Update v2
Content: `v2/content.py` (pages), `v2/dict.json` + `v2/phrases.json` (word cards), `v2/app.html` (app).
`python3 v2/build.py && wrangler deploy` (build fails if a page uses a clip without audio).

## Worker
`src/worker.js`: audio with byte ranges (Safari) for all four paths from one folder, and
`<base>/api/state` with a separate KV prefix per site.
