// Terme verstehen: serves the workbook and stores each learner's progress in Workers KV.
//
// Routes
//   GET  /api/state?user=<name>   -> { state, rev }   (state is null if nothing saved yet)
//   PUT  /api/state?user=<name>   body: state JSON    -> { rev }
//        header If-Match: <rev you last saw>  ("" for a first save)
//        409 if someone saved in between; the page then reloads, merges and retries.
//   Every /api request needs the header  X-Family-Code: <FAMILY_CODE secret>.
//   Everything else is served from ./public (the workbook page).

const MAX_BYTES = 256 * 1024;              // one learner's state is a few KB; this is a hard ceiling
const USER_RE = /^[a-z0-9-]{1,32}$/;
// The page lives at jadnohra.com/tutor/2026-mathe-terme/ ; the -test copy keeps its progress under separate keys.
const BASES = { "/tutor/2026-mathe-terme": "state:", "/tutor/2026-mathe-terme-test": "test-state:" };

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const m = /^(\/tutor\/[^/]+)\/api\/(.*)$/.exec(url.pathname);
    if (m && BASES[m[1]] && m[2] === "state") return handleState(request, env, url, BASES[m[1]]);
    if (m) return json({ error: "not found" }, 404);
    const res = await env.ASSETS.fetch(request);
    const out = new Response(res.body, res);
    out.headers.set("X-Robots-Tag", "noindex, nofollow");   // unlisted: keep it out of search engines
    return out;
  },
};

async function handleState(request, env, url, prefix) {
  if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(request, env) });

  // Open by URL: no code needed unless a FAMILY_CODE secret is set (npx wrangler secret put FAMILY_CODE).
  if (env.FAMILY_CODE) {
    const code = request.headers.get("X-Family-Code") || "";
    if (!(await sameSecret(code, env.FAMILY_CODE))) return json({ error: "wrong code" }, 401, request, env);
  }

  const user = (url.searchParams.get("user") || "").toLowerCase();
  if (!USER_RE.test(user)) return json({ error: "bad user name" }, 400, request, env);
  const key = prefix + user;

  if (request.method === "GET") {
    const { value, metadata } = await env.STATE.getWithMetadata(key, { type: "json" });
    return json({ state: value || null, rev: (metadata && metadata.rev) || "" }, 200, request, env);
  }

  if (request.method === "PUT") {
    const text = await request.text();
    if (text.length > MAX_BYTES) return json({ error: "too large" }, 413, request, env);
    let state;
    try { state = JSON.parse(text); } catch { return json({ error: "not json" }, 400, request, env); }
    if (!state || typeof state !== "object" || Array.isArray(state)) return json({ error: "bad state" }, 400, request, env);

    // optimistic concurrency: refuse if the client did not see the latest save
    const current = await env.STATE.getWithMetadata(key);
    const currentRev = (current.metadata && current.metadata.rev) || "";
    const seen = request.headers.get("If-Match") || "";
    if (currentRev && seen !== currentRev) return json({ error: "conflict", rev: currentRev }, 409, request, env);

    const rev = Date.now().toString(36) + "-" + crypto.randomUUID().slice(0, 8);
    await env.STATE.put(key, JSON.stringify(state), { metadata: { rev, at: new Date().toISOString() } });
    return json({ rev }, 200, request, env);
  }

  return json({ error: "method not allowed" }, 405, request, env);
}

// constant-time comparison of two strings via SHA-256
async function sameSecret(a, b) {
  const enc = new TextEncoder();
  const [ha, hb] = await Promise.all([crypto.subtle.digest("SHA-256", enc.encode(a)), crypto.subtle.digest("SHA-256", enc.encode(b))]);
  const x = new Uint8Array(ha), y = new Uint8Array(hb);
  let d = 0;
  for (let i = 0; i < x.length; i++) d |= x[i] ^ y[i];
  return d === 0;
}

// Same-origin use needs no CORS. If the page is hosted elsewhere, list its origin in ALLOWED_ORIGIN.
function cors(request, env) {
  const origin = request.headers.get("Origin");
  if (!origin || !env.ALLOWED_ORIGIN || origin !== env.ALLOWED_ORIGIN) return {};
  return {
    "Access-Control-Allow-Origin": origin,
    "Access-Control-Allow-Methods": "GET, PUT, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, X-Family-Code, If-Match",
    "Access-Control-Max-Age": "86400",
    "Vary": "Origin",
  };
}

function json(body, status = 200, request, env) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", "X-Robots-Tag": "noindex", ...(request ? cors(request, env) : {}) },
  });
}
