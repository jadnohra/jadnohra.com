"""One-time move: progress saved before names existed (user "default") becomes Emy's.

For every real (non-test) record ending in "default" it merges that record into the matching "emy" record,
newest change winning per item (the same rule the pages use), and writes it with a fresh revision so open
pages re-read and merge. The "default" records are left untouched as a backup.

usage: python3 shared/migrate_default_to_emy.py         (from apps/, wrangler logged in)
"""
import json, os, subprocess, sys, tempfile, time, uuid

APPS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIGS = ["tutor-2026-mathe-terme/wrangler.toml", "tutor-2026-francais-lyon/wrangler.toml"]   # Zusatz shares the French namespace
REAL = ("state:", "v2-state:", "zusatz:")


def kv(cfg, *args):
    r = subprocess.run(["wrangler", "kv", *args, "--binding", "STATE", "--remote", "--config", cfg], capture_output=True, text=True)
    if r.returncode: sys.exit(f"wrangler kv {' '.join(args[:2])} failed: {r.stderr[-300:]}")
    return r.stdout


def merge(emy, old):
    """Per item, the newer timestamp wins; Emy's own value wins ties and anything without timestamps."""
    out = dict(old); out.update(emy)
    for k in set(emy) | set(old):
        a, b = emy.get(k), old.get(k)
        if isinstance(a, dict) and isinstance(b, dict):
            if "ts" in a or "ts" in b:                                   # a single stamped value (pos)
                out[k] = a if (a.get("ts") or 0) >= (b.get("ts") or 0) else b
            else:                                                       # a map of stamped items (stars, notes, …)
                m = dict(b)
                for ik, iv in a.items():
                    ov = b.get(ik)
                    if not isinstance(ov, dict) or not isinstance(iv, dict) or (iv.get("ts") or 0) >= (ov.get("ts") or 0):
                        m[ik] = iv
                out[k] = m
    return out


for rel in CONFIGS:
    cfg = os.path.join(APPS, rel)
    keys = [k["name"] for k in json.loads(kv(cfg, "key", "list"))]
    for key in keys:
        if not key.endswith(":default") or not key.startswith(REAL) or "test" in key.split(":")[0]:
            continue
        target = key[: -len("default")] + "emy"
        old = json.loads(kv(cfg, "key", "get", key) or "null") or {}
        emy = json.loads(kv(cfg, "key", "get", target) or "null") if target in keys else {}
        new = merge(emy or {}, old)
        rev = format(int(time.time() * 1000), "x") + "-" + uuid.uuid4().hex[:8]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(new, f, ensure_ascii=False); path = f.name
        meta = json.dumps({"rev": rev, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "from": key})
        kv(cfg, "key", "put", target, "--path", path, "--metadata", meta); os.unlink(path)
        count = lambda s: sum(len(v) for v in s.values() if isinstance(v, dict) and "ts" not in v)
        print(f"{rel.split('/')[0]}: {key} -> {target}  ({count(old)} items from default, {count(emy or {})} already Emy's, {count(new)} now)")
