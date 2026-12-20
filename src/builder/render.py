"""Turns a post's Markdown (with VisitingAgadir shortcodes) into HTML.

Shortcodes the admin editor inserts (one block each):
  {{< youtube ID >}}
  {{< figure src="..." caption="..." credit="..." >}}
  {{< gallery src="a.jpg | b.jpg | c.jpg" caption="..." >}}
  {{< tip title="..." >}} text {{< /tip >}}
  {{< quote by="..." >}} text {{< /quote >}}
  {{< facts >}} Label: value (one per line) {{< /facts >}}
  {{< book type="hotels|tours|insurance" >}}
  {{< map query="Taghazout, Morocco" >}}
  {{< video src="/images/uploads/clip.mp4" caption="..." >}}
"""
import html, re
import markdown as md

AFFILIATES = {
    "hotels": ("https://booking.tpk.ro/7dUAsPni", "Where to stay", "Hotels, riads and surf houses", "Find hotels on Booking.com"),
    "tours": ("https://getyourguide.tpk.ro/iUBHX1DG", "Things to do", "Day trips, surf lessons and tours", "Book tours on GetYourGuide"),
    "insurance": ("https://insubuy.tpk.ro/CPw1fY7d", "Travel insurance", "Coverage for US travelers", "Get travel insurance"),
}


def attrs(s):
    return {k: v for k, v in re.findall(r'(\w+)="([^"]*)"', s)}


def inline_md(text):
    out = md.markdown(text or "")
    return re.sub(r"^<p>(.*)</p>$", r"\1", out.strip(), flags=re.S)


def youtube_id(v):
    v = v.strip()
    m = re.search(r"(?:v=|youtu\.be/|embed/|shorts/)([A-Za-z0-9_-]{11})", v)
    return m.group(1) if m else v


def img_src(url, w):
    """Sized URL for Unsplash images; local uploads and other URLs as they are."""
    if "images.unsplash.com" in url and "?" not in url:
        return f"{url}?auto=format&fit=crop&w={w}&q=75"
    return url


def render(body):
    blocks = []

    def keep(htmlblock):
        blocks.append(htmlblock)
        return f"\n\nZZBLOCK{len(blocks) - 1}ZZ\n\n"

    def paired(name, fn):
        nonlocal body
        body = re.sub(r"\{\{<\s*" + name + r"\b([^>]*)>\}\}([\s\S]*?)\{\{<\s*/" + name + r"\s*>\}\}",
                      lambda m: keep(fn(attrs(m.group(1)), m.group(2).strip())), body)

    def single(name, fn):
        nonlocal body
        body = re.sub(r"\{\{<\s*" + name + r"\b(.*?)>\}\}", lambda m: keep(fn(m.group(1).strip(), attrs(m.group(1)))), body)

    paired("tip", lambda a, t: f'<aside class="tipbox"><b>{html.escape(a.get("title", "Tip"))}</b>{md.markdown(t)}</aside>')
    paired("quote", lambda a, t: f'<blockquote class="pull">{md.markdown(t)}' + (f'<cite>— {html.escape(a["by"])}</cite>' if a.get("by") else "") + "</blockquote>")
    paired("facts", lambda a, t: '<dl class="factbox">' + "".join(
        f"<dt>{html.escape(l.split(':', 1)[0].strip())}</dt><dd>{inline_md(l.split(':', 1)[1].strip())}</dd>"
        for l in t.splitlines() if ":" in l) + "</dl>")
    single("youtube", lambda raw, a: f'<div class="embed"><iframe src="https://www.youtube-nocookie.com/embed/{youtube_id(a.get("id", raw.split()[0] if raw else ""))}" title="YouTube video" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>')
    single("figure", lambda raw, a: f'<figure class="inline"><img src="{img_src(a.get("src", ""), 1200)}" alt="{html.escape(a.get("caption", ""))}" loading="lazy">'
           + (f'<figcaption>{html.escape(a.get("caption", ""))}{". " if a.get("caption") and a.get("credit") else ""}{inline_md(a.get("credit", ""))}</figcaption>' if a.get("caption") or a.get("credit") else "") + "</figure>")
    single("gallery", lambda raw, a: '<figure class="gallery"><div>' + "".join(
        f'<img src="{img_src(u.strip(), 800)}" alt="" loading="lazy">' for u in a.get("src", "").split("|") if u.strip()) + "</div>"
        + (f'<figcaption>{inline_md(a["caption"])}</figcaption>' if a.get("caption") else "") + "</figure>")
    single("book", lambda raw, a: (lambda x: f'<a class="bookcard" href="{x[0]}" target="_blank" rel="sponsored nofollow noopener"><span><b>{x[1]}</b>{x[2]}</span><em class="btn">{x[3]}</em></a>')(AFFILIATES.get(a.get("type", "hotels"), AFFILIATES["hotels"])))
    single("map", lambda raw, a: f'<div class="embed map"><iframe src="https://www.google.com/maps?q={html.escape(a.get("query", "Agadir, Morocco")).replace(" ", "+")}&output=embed" title="Map of {html.escape(a.get("query", ""))}" loading="lazy"></iframe></div>')
    single("video", lambda raw, a: f'<figure class="inline"><video src="{html.escape(a.get("src", ""))}" controls playsinline preload="metadata"></video>'
           + (f'<figcaption>{html.escape(a["caption"])}</figcaption>' if a.get("caption") else "") + "</figure>")

    out = md.markdown(body, extensions=["extra", "sane_lists"])
    for i, b in enumerate(blocks):
        out = out.replace(f"<p>ZZBLOCK{i}ZZ</p>", b).replace(f"ZZBLOCK{i}ZZ", b)

    # links: bare slugs are other posts, http(s) links open in a new tab with an arrow
    def link(m):
        href, rest, text = m.group(1), m.group(2), m.group(3)
        if re.fullmatch(r"[a-z0-9-]+", href):
            return f'<a href="{href}.html"{rest}>{text}</a>'
        if href.startswith("http"):
            return f'<a href="{href}" target="_blank" rel="noopener"{rest}>{text} <span class="ext" aria-hidden="true">↗</span></a>'
        return m.group(0)
    out = re.sub(r'<a href="([^"]+)"([^>]*)>(.*?)</a>', link, out)
    out = re.sub(r'<img ([^>]*?)src="(https://images\.unsplash\.com/[^"?]+)"', lambda m: f'<img {m.group(1)}src="{img_src(m.group(2), 1200)}"', out)
    out = re.sub(r"<img (?![^>]*loading=)", '<img loading="lazy" ', out)
    return out
