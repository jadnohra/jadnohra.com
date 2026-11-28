// French Zusatztexte on jadnohra.com: /tutor/2026-francais-zusatz/ (+ -test copy).
// Four texts (lumieres, guignol, canuts, musee) plus fallen/ and eltern/, all saving through one API:
//   GET/PUT <base>/api/state?user=<name>&app=<page id>   -> KV key <prefix><app>:<user>
// Audio for both paths comes from one folder, with byte ranges (Safari needs them).

const AUDIO = "/tutor/2026-francais-zusatz/audio/";
const BASES = { "/tutor/2026-francais-zusatz": "zusatz:", "/tutor/2026-francais-zusatz-test": "zusatz-test:" };
const MAX_BYTES = 256 * 1024;
const USER_RE = /^[a-z0-9-]{1,32}$/, APP_RE = /^[a-z0-9-]{1,48}$/;

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const api = /^(\/tutor\/[^/]+)\/api\/(.*)$/.exec(url.pathname);
    if (api) return BASES[api[1]] && api[2] === "state" ? handleState(request, env, url, BASES[api[1]]) : json({ error: "not found" }, 404);
    const au = /^\/tutor\/2026-francais-zusatz(?:-test)?\/audio\/(.+)$/.exec(url.pathname);
    if (au) return serveAudio(request, env, new URL(AUDIO + au[1], url));
    return env.ASSETS.fetch(request);
  },
};

async function serveAudio(request, env, target) {
  const res = await env.ASSETS.fetch(new Request(target, { method: "GET" }));
  if (!res.ok || !target.pathname.endsWith(".mp3")) return res;
  const body = await res.arrayBuffer(), size = body.byteLength;
  const headers = new Headers(res.headers);
  headers.set("Content-Type", "audio/mpeg"); headers.set("Accept-Ranges", "bytes");
  headers.set("Cache-Control", "public, max-age=86400"); headers.delete("Content-Encoding");
  const m = /^bytes=(\d*)-(\d*)$/.exec(request.headers.get("Range") || "");
  if (!m) { headers.set("Content-Length", String(size)); return new Response(request.method === "HEAD" ? null : body, { status: 200, headers }); }
  let start, end;
  if (m[1] === "") { start = Math.max(0, size - Number(m[2])); end = size - 1; }
  else { start = Number(m[1]); end = m[2] === "" ? size - 1 : Math.min(Number(m[2]), size - 1); }
  if (start >= size || start > end) { headers.set("Content-Range", `bytes */${size}`); return new Response(null, { status: 416, headers }); }
  headers.set("Content-Range", `bytes ${start}-${end}/${size}`); headers.set("Content-Length", String(end - start + 1));
  return new Response(request.method === "HEAD" ? null : body.slice(start, end + 1), { status: 206, headers });
}

async function handleState(request, env, url, prefix) {
  if (request.method === "OPTIONS") return new Response(null, { status: 204 });
  const user = (url.searchParams.get("user") || "").toLowerCase();
  const app = (url.searchParams.get("app") || "main").toLowerCase();
  if (!USER_RE.test(user)) return json({ error: "bad user name" }, 400);
  if (!APP_RE.test(app)) return json({ error: "bad app" }, 400);
  const key = prefix + app + ":" + user;
  if (request.method === "GET") {
    const { value, metadata } = await env.STATE.getWithMetadata(key, { type: "json" });
    return json({ state: value || null, rev: (metadata && metadata.rev) || "" });
  }
  if (request.method === "PUT") {
    const text = await request.text();
    if (text.length > MAX_BYTES) return json({ error: "too large" }, 413);
    let state;
    try { state = JSON.parse(text); } catch { return json({ error: "not json" }, 400); }
    if (!state || typeof state !== "object" || Array.isArray(state)) return json({ error: "bad state" }, 400);
    const current = await env.STATE.getWithMetadata(key);
    const currentRev = (current.metadata && current.metadata.rev) || "";
    if (currentRev && (request.headers.get("If-Match") || "") !== currentRev) return json({ error: "conflict", rev: currentRev }, 409);
    const rev = Date.now().toString(36) + "-" + crypto.randomUUID().slice(0, 8);
    await env.STATE.put(key, JSON.stringify(state), { metadata: { rev, at: new Date().toISOString() } });
    return json({ rev });
  }
  return json({ error: "method not allowed" }, 405);
}

function json(body, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", "X-Robots-Tag": "noindex" } });
}
