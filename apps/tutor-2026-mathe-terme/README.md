# Terme verstehen (jadnohra.com/tutor/2026-mathe-terme/)

Unlisted workbook. Progress saves to Workers KV automatically (learner `default`), no settings.

- Real page: https://jadnohra.com/tutor/2026-mathe-terme/
- Test copy: https://jadnohra.com/tutor/2026-mathe-terme-test/ (red TEST badge; its own progress on
  the server and in the browser, so trying things never touches the real one)

Update:
- `./update.sh --test ~/Downloads/terme-site.zip`  try a new version on the test copy only
- `./update.sh ~/Downloads/terme-site.zip`         put it live (rebuilds real page and test copy)

`../shared/patch_page.py` adapts the page from the zip (API path, auto-save, hidden settings, start on the list,
tap-to-remove "gesehen" dot, test isolation). Original setup notes below.

---


One Cloudflare Worker serves the workbook page and saves each learner's progress (stars, notes, answers, trap picks, position, seen pages) in Workers KV.

```
terme-site/
├── public/index.html   the workbook (single self-contained page)
├── src/worker.js       serves the page + /api/state
└── wrangler.toml       Worker config (KV binding to fill in)
```

## Deploy (about 5 minutes)

Requires Node.js 18+ and a Cloudflare account.

```bash
cd terme-site
npx wrangler login                          # opens the browser once
npx wrangler kv namespace create STATE      # prints an id
# paste that id into wrangler.toml under [[kv_namespaces]]
npx wrangler secret put FAMILY_CODE         # type the family code (anything long enough)
npx wrangler deploy                         # prints the URL, e.g. https://terme-verstehen.<you>.workers.dev
```

To use your own domain: Cloudflare dashboard → Workers & Pages → terme-verstehen → Settings → Domains & Routes → Add custom domain.

## Using it

Open the URL and tap **☁ Nur hier** in the top bar. Enter a **name** (lowercase, e.g. `lina`) and the **family code**, then tap **Verbinden**. From then on everything syncs. On another device, enter the same name and code and the progress appears.

Without connecting, everything is still saved in that browser on that device.

## How saving works

- Every change is stored locally first and synced to the cloud about 1.5 s later, and whenever the page becomes visible or the device comes back online.
- Two devices are merged per item (each star, note, answer and trap pick carries a timestamp; the newest wins), so nothing is overwritten wholesale.
- The server refuses a save that didn't see the latest version (HTTP 409); the page then re-reads, merges and retries.
- KV is eventually consistent across Cloudflare locations (usually seconds, up to about a minute), which is fine for one family.
- One learner's state is a few kilobytes; the Worker caps it at 256 KB. KV's free tier (100k reads, 1k writes per day) is plenty for a family.

## Security notes

- The family code is a shared secret, sent over HTTPS in a header and compared in constant time. Anyone with the code can read and write any name under it, which suits a family.
- Names are limited to `a-z`, `0-9` and `-`, max 32 characters.
- The code is kept in the browser's local storage so you don't have to retype it. Tap **Trennen** in the dialog to forget it on a shared computer.
- To change the code: `npx wrangler secret put FAMILY_CODE` again. Saved progress stays.

## Updating the workbook

Replace `public/index.html` and run `npx wrangler deploy`. Progress is keyed by page titles, so existing stars and notes stay attached as long as a page keeps its title.

## Backup

In the ☁ dialog, **Sicherung kopieren** copies the full progress as text; **Sicherung einfügen** merges it back in.

To list or download everything server-side:

```bash
npx wrangler kv key list --binding STATE --remote
npx wrangler kv key get "state:lina" --binding STATE --remote
```
