"""Build the Singularity Watch article pages from the copied LinkedIn articles.

Sources (this folder): linkedin-<slug>-<year>.json (text blocks + comments, saved from the LinkedIn article page)
and <slug>-cover.jpg. Output: site/singularity/<page>/index.html + cover.jpg.

usage: python3 scripts/singularity/build.py
"""
import html, json, pathlib, re, shutil

HERE = pathlib.Path(__file__).resolve().parent
SITE = HERE.parent.parent / "site" / "singularity"

# reactions/comments as shown on LinkedIn on STATS_AS_OF (LinkedIn shows no view counts for articles this old;
# its comment count includes deleted or hidden comments, so it is higher than the comments copied here)
STATS_AS_OF = "December 2026"

ARTICLES = [
    {"src": "linkedin-intelligence-2016.json", "cover": "intelligence-cover.jpg", "page": "simple-brutal-definition-of-intelligence",
     "credit": "https://pixabay.com/en/users/stevepb-282134/", "reactions": 95, "comments": 140},
    {"src": "linkedin-self-consciousness-2017.json", "cover": "self-consciousness-cover.jpg", "page": "self-consciousness-is-a-wild-goose-chase",
     "credit": "https://pixabay.com/en/black-and-white-ball-mirroring-1260282/", "reactions": 44, "comments": 36},
]

STYLE = """<style>
.content p { margin-bottom: 0.6rem; }
.article-date { color: #999; font-size: 0.9em; }
.article-img { max-width: 100%; margin: 1rem 0; text-align: center; }
.article-img img { max-width: 100%; display: inline-block; }
.article-img .credit { font-size: 0.75em; color: #999; }
.article-img .credit a { color: #999; }
.comments { margin-top: 1.5rem; }
.cm { border-left: 2px solid #ddd; padding: 0.2rem 0 0.2rem 0.8rem; margin: 0.9rem 0; }
.cm.reply { margin-left: 1.6rem; }
.cm.me { border-left-color: #888; }
.cm .who { font-weight: bold; }
.cm .tag { font-size: 0.75em; color: #999; margin-left: 0.4rem; }
.cm p { margin: 0.25rem 0; }
</style>"""


def linkify(text):
    """Escape a plain-text comment, turn URLs into links and line breaks into paragraphs."""
    out = []
    for para in re.split(r"\n\s*\n", text.strip()):
        e = html.escape(para)
        e = re.sub(r"(https?://[^\s<]+[^\s<.,;:!?)\]'\"])", r'<a href="\1">\1</a>', e)
        out.append("<p>" + e.replace("\n", "<br>") + "</p>")
    return "\n".join(out)


def body(blocks):
    out = []
    for b in blocks:
        if "img" in b or "h" in b:        # cover photo, title, author photo and author name come from the template
            continue
        if "p" in b:
            p = b["p"]
            inner = re.fullmatch(r"\s*<strong>(.*?)</strong>\s*", p)
            if inner and len(re.sub("<[^>]+>", "", inner.group(1))) <= 45:
                out.append(f"<h3>{inner.group(1)}</h3>")      # short bold line = section heading
            else:
                out.append(f"<p>{p}</p>")
        elif "list" in b:
            tag = b["list"].lower()
            out.append(f"<{tag}>" + "".join(f"<li>{i}</li>" for i in b["items"]) + f"</{tag}>")
        elif "quote" in b:
            out.append(f"<blockquote>{html.escape(b['quote'])}</blockquote>")
        elif "hr" in b:
            out.append("<hr>")
    html_ = "\n\n".join(out)
    return re.sub(r'<a href="(https?://[^"]+)">', r'<a href="\1" rel="nofollow">', html_)


def comments(cs, url):
    rows = []
    for c in cs:
        me = c.get("a")
        cls = "cm" + (" reply" if c.get("r") else "") + (" me" if me else "")
        tag = '<span class="tag">author</span>' if me else ""
        rows.append(f'<div class="{cls}"><span class="who">{html.escape(c["n"])}</span>{tag}\n{linkify(c["x"])}</div>')
    head = (f'<h2>Comments</h2>\n<p class="article-date">{len(cs)} comments from the '
            f'<a href="{url}">discussion on LinkedIn</a> ↗, copied as they were.</p>')
    return '<div class="comments">\n' + head + "\n" + "\n".join(rows) + "\n</div>"


def page(a, d):
    title, url = d["title"], d["url"]
    first = re.sub("<[^>]+>", "", next(b["p"] for b in d["blocks"] if "p" in b and len(b["p"]) > 80))
    desc = html.escape(first[:155].rsplit(" ", 1)[0] + "…")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(title)} — jadnohra.com</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://jadnohra.com/singularity/{a['page']}/cover.jpg">
<meta property="og:url" content="https://jadnohra.com/singularity/{a['page']}/">
<meta property="og:type" content="article">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="https://jadnohra.com/singularity/{a['page']}/">
<link rel="stylesheet" href="/css/editor.css">
{STYLE}
</head>
<body data-page="singularity">
<div class="content">
<h1>{html.escape(title)}</h1>
<p class="article-date">{d['published']} · Originally published on <a href="{url}">LinkedIn</a> ↗ · Part of <a href="/singularity/">Singularity Watch</a></p>
<p class="article-date">On LinkedIn: {a['reactions']} reactions · {a['comments']} comments (as of {STATS_AS_OF})</p>
<div class="article-img">
<img src="cover.jpg" alt="{html.escape(title)}">
<div class="credit">Photo: <a href="{a['credit']}">Pixabay</a></div>
</div>

{body(d['blocks'])}

<hr>
{comments(d['comments'], url)}

<hr>
<p><a href="/singularity/">← Singularity Watch</a></p>
</div>
<script src="/js/shell.js"></script>
</body>
</html>
"""


for a in ARTICLES:
    d = json.loads((HERE / a["src"]).read_text(encoding="utf-8"))
    out = SITE / a["page"]
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page(a, d), encoding="utf-8")
    shutil.copyfile(HERE / a["cover"], out / "cover.jpg")
    print(f"built site/singularity/{a['page']}/ — {d['title']} ({len(d['comments'])} comments)")
