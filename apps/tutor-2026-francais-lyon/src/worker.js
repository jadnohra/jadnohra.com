// Serves the French workbook. Audio goes through here so byte-range requests get a proper 206:
// Safari (iPhone, iPad, Mac) refuses to play media from a server that ignores Range.
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const res = await env.ASSETS.fetch(request.url, { method: request.method === "HEAD" ? "HEAD" : "GET" });
    if (!url.pathname.endsWith(".mp3") || !res.ok) return res;

    const body = await res.arrayBuffer();
    const size = body.byteLength;
    const headers = new Headers(res.headers);
    headers.set("Content-Type", "audio/mpeg");
    headers.set("Accept-Ranges", "bytes");
    headers.set("Cache-Control", "public, max-age=86400");
    headers.delete("Content-Encoding");

    const m = /^bytes=(\d*)-(\d*)$/.exec(request.headers.get("Range") || "");
    if (!m) {
      headers.set("Content-Length", String(size));
      return new Response(request.method === "HEAD" ? null : body, { status: 200, headers });
    }
    let start, end;
    if (m[1] === "") { start = Math.max(0, size - Number(m[2])); end = size - 1; }   // last N bytes
    else { start = Number(m[1]); end = m[2] === "" ? size - 1 : Math.min(Number(m[2]), size - 1); }
    if (start >= size || start > end) {
      headers.set("Content-Range", `bytes */${size}`);
      return new Response(null, { status: 416, headers });
    }
    headers.set("Content-Range", `bytes ${start}-${end}/${size}`);
    headers.set("Content-Length", String(end - start + 1));
    return new Response(request.method === "HEAD" ? null : body.slice(start, end + 1), { status: 206, headers });
  },
};
