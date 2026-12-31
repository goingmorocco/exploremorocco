import os, re, sys, json, html, shutil, argparse
from datetime import date
import yaml
sys.path.insert(0, os.path.dirname(__file__))
from render import render, img_src, inline_md

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--base", default="/")
ap.add_argument("--site", default="")
ap.add_argument("--htaccess", action="store_true")
args = ap.parse_args()
OUT, BASE, SITE_URL = args.out, args.base, args.site.rstrip("/")
CANON = "https://visitingagadir.com"  # the main domain: every copy of the site points search engines here
def canon_url(path): return CANON + "/" + ("" if path == "index.html" else path)
def abs_img(u):
    if u.startswith("http"): return img_src(u, 1200)
    return CANON + "/" + (u[len(BASE):] if u.startswith(BASE) else u.lstrip("/"))
CFG = json.load(open(os.path.join(HERE, "site.json")))
TEAM = CFG["team"]
SITE = "VisitingAgadir.com"
TAGLINE = "Agadir and the best day trips and road trips around it"

def initials(n): return "".join(w[0] for w in n.split()[:2]).upper()
def local(u): return (BASE + u.lstrip("/")) if u.startswith("/images/") else u

POSTS = []
pdir = os.path.join(REPO, "src", "content", "posts")
for fn in sorted(os.listdir(pdir)):
    if not fn.endswith(".md"): continue
    raw = open(os.path.join(pdir, fn), encoding="utf-8").read()
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", raw, re.S)
    fm, body = (yaml.safe_load(m.group(1)) or {}, m.group(2)) if m else ({}, raw)
    if fm.get("draft"): continue
    d = fm.get("date") or date.today()
    d = d.isoformat()[:10] if hasattr(d, "isoformat") else str(d)[:10]
    up = fm.get("updated") or d
    up = up.isoformat()[:10] if hasattr(up, "isoformat") else str(up)[:10]
    authors = [a for a in (fm.get("authors") or []) if a in TEAM] or ["youssef"]
    html_body = render(body).replace('src="/images/', f'src="{BASE}images/')
    cover = local(fm.get("cover") or CFG["home_cover"])
    POSTS.append(dict(slug=fn[:-3], title=fm.get("title", fn[:-3]), date=d, updated=max(up, d), city=fm.get("city", "Agadir"),
        tag=fm.get("category", "City Guide"), authors=authors, excerpt=fm.get("excerpt", ""), desc=fm.get("description") or fm.get("excerpt", ""),
        cover=cover, cap=fm.get("cover_caption", ""), credit=inline_md(fm.get("cover_credit", "")), body=html_body,
        faq=[f for f in (fm.get("faq") or []) if f.get("q") and f.get("a")]))
POSTS.sort(key=lambda p: p["date"], reverse=True)
BYSLUG = {p["slug"]: p for p in POSTS}

# ---------- vector art ----------
LOGO_ICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 31 120 86" role="img" aria-label="VisitingAgadir.com logo">
<defs><clipPath id="lc"><circle cx="60" cy="60" r="56"/></clipPath></defs>
<g clip-path="url(#lc)">
<circle cx="44" cy="52" r="17" fill="#FFFFFF" stroke="#111111" stroke-width="3.2"/>
<path d="M0 76 Q15 68 30 76 T60 76 T90 76 T120 76 V120 H0 Z" fill="#5AB0E0"/>
<path d="M0 86 Q15 79 30 86 T60 86 T90 86 T120 86 V120 H0 Z" fill="#0077BE"/>
<path d="M90 104 Q87 82 92 58" stroke="#111111" stroke-width="3.4" fill="none" stroke-linecap="round"/>
<path d="M92 58 q-12 -3 -18 6 M92 58 q12 -4 17 5 M92 58 q-6 -10 -16 -9 M92 58 q7 -10 16 -7 M92 58 q1 -11 -3 -15" stroke="#111111" stroke-width="3.2" fill="none" stroke-linecap="round"/>
<path d="M0 100 C22 88 44 92 62 98 S100 90 120 96 V120 H0 Z" fill="#E1BF92"/>
<path d="M0 110 C26 102 52 106 76 110 S108 104 120 108 V120 H0 Z" fill="#D3AB78"/>
</g>
</svg>"""

def wave(y, amp, color, w=1200, h=500, n=6, phase=0):
    step = w / n
    d = f"M0 {y} "
    for i in range(n):
        x1 = i * step + step / 2; x2 = (i + 1) * step
        a = amp if (i + phase) % 2 == 0 else -amp
        d += f"Q{x1:.0f} {y + a} {x2:.0f} {y} "
    return f'<path d="{d}V{h} H0 Z" fill="{color}"/>'

def palm(x, base, hgt, s=1.0, c="#22312A"):
    top = base - hgt
    leaves = "".join(f'<path d="M{x} {top} q{dx*s:.0f} {dy*s:.0f} {ex*s:.0f} {ey*s:.0f}" stroke="{c}" stroke-width="{7*s:.1f}" fill="none" stroke-linecap="round"/>'
                     for dx, dy, ex, ey in [(-40,-25,-80,10),(40,-25,80,10),(-25,-40,-60,-30),(25,-40,60,-30),(-5,-40,-10,-55),(-50,0,-70,40),(50,0,70,40)])
    return f'<path d="M{x} {base} Q{x+10*s:.0f} {base-hgt/2:.0f} {x} {top}" stroke="{c}" stroke-width="{9*s:.1f}" fill="none"/>' + leaves

def scene(kind, pal, uid):
    a, b, c = pal
    g = f'<defs><linearGradient id="s{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs>'
    g += f'<rect width="1200" height="500" fill="url(#s{uid})"/>'
    g += '<circle cx="880" cy="170" r="80" fill="#FFF4D6" opacity=".9"/><circle cx="880" cy="170" r="120" fill="#FFF4D6" opacity=".18"/>'
    if kind in ("ocean", "waves", "cliffs", "caves", "birds"):
        if kind == "cliffs" or kind == "caves":
            g += f'<path d="M0 160 L120 150 L230 190 L300 260 L330 500 H0 Z" fill="{c}" opacity=".95"/>'
            g += f'<path d="M1200 210 L1080 230 L1000 290 L960 500 H1200 Z" fill="{c}" opacity=".8"/>'
            if kind == "caves":
                for x, y in [(60, 300), (150, 340), (90, 400), (210, 400)]:
                    g += f'<path d="M{x} {y+40} v-22 a18 18 0 0 1 36 0 v22 Z" fill="#1d1d1d" opacity=".55"/><rect x="{x+12}" y="{y+18}" width="12" height="22" fill="#4FA3D1"/>'
        g += wave(330, 14, c, phase=0) + wave(370, 18, "#ffffff22") + wave(395, 16, c, phase=1)
        g += wave(440, 12, "#F7EBDD", n=4)
        if kind == "waves":
            g += '<path d="M300 330 q60 -70 140 -40 q-50 0 -60 40 Z" fill="#ffffff" opacity=".7"/>'
        if kind == "birds":
            for x, y, s in [(300, 120, 1), (360, 150, .8), (420, 105, .9), (520, 140, .7), (600, 110, .6)]:
                g += f'<path d="M{x} {y} q{12*s} -12 {24*s} 0 q{12*s} -12 {24*s} 0" stroke="#2A2320" stroke-width="3" fill="none"/>'
            g += '<path d="M0 360 Q300 320 600 360 L600 500 H0Z" fill="#C9B27C"/>'
        if kind == "ocean":
            g += palm(1060, 470, 190) + palm(1130, 470, 150, .8)
    if kind == "palms":
        g += f'<path d="M0 200 L200 120 L330 260 L330 500 H0 Z" fill="{c}" opacity=".7"/><path d="M1200 180 L1010 110 L880 260 L880 500 H1200 Z" fill="{c}" opacity=".7"/>'
        g += '<path d="M330 380 Q600 340 880 380 V500 H330Z" fill="#4FC3C7"/>'
        g += palm(400, 400, 210, 1, "#1F3D2B") + palm(800, 400, 240, 1.1, "#1F3D2B") + palm(1000, 420, 170, .8, "#1F3D2B")
        g += wave(450, 8, c, n=4)
    if kind == "walls":
        g += wave(380, 10, "#8EA65B", n=5)
        g += f'<rect x="0" y="260" width="1200" height="240" fill="{c}"/>'
        for x in range(0, 1200, 40):
            g += f'<rect x="{x}" y="244" width="24" height="18" fill="{c}"/>'
        for x in (200, 600, 1000):
            g += f'<rect x="{x-50}" y="200" width="100" height="300" fill="{c}"/>'
            for dx in range(-50, 50, 25):
                g += f'<rect x="{x+dx}" y="186" width="14" height="16" fill="{c}"/>'
        g += '<path d="M560 500 V400 a40 40 0 0 1 80 0 V500 Z" fill="#2A2320" opacity=".55"/>'
        g += palm(400, 260, 140, .8) + palm(820, 260, 170, .9)
    if kind == "rocks":
        g += f'<path d="M0 260 L150 180 L300 230 L470 150 L640 240 L820 170 L1000 230 L1200 190 V500 H0Z" fill="{c}" opacity=".6"/>'
        for x, y, r, col in [(220, 400, 90, "#3E7CB1"), (380, 420, 70, "#5DA9E9"), (300, 330, 55, "#3E7CB1"), (760, 410, 100, c), (930, 430, 70, "#D9736B"), (860, 340, 60, "#B5523B")]:
            g += f'<ellipse cx="{x}" cy="{y}" rx="{r*1.2}" ry="{r}" fill="{col}"/>'
        g += '<path d="M0 470 H1200 V500 H0Z" fill="#E6C9A8"/>'
        for x in (560, 640):
            g += f'<path d="M{x} 470 V420" stroke="#5B4636" stroke-width="5"/><circle cx="{x}" cy="410" r="26" fill="#F7B7C7"/>'
    if kind == "desert":
        g += f'<path d="M0 330 Q200 250 420 320 T860 300 T1200 310 V500 H0Z" fill="{c}" opacity=".55"/>'
        g += '<path d="M0 390 Q260 330 520 390 T1200 380 V500 H0Z" fill="#E9B872"/>'
        g += '<path d="M0 440 Q300 400 620 440 T1200 440 V500 H0Z" fill="#D99A55"/>'
        g += palm(160, 420, 170, .9) + palm(240, 430, 130, .7) + palm(1040, 420, 150, .8)
        g += f'<rect x="620" y="330" width="160" height="70" fill="{c}"/><rect x="600" y="300" width="40" height="100" fill="{c}"/><rect x="760" y="300" width="40" height="100" fill="{c}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 500" preserveAspectRatio="xMidYMid slice" role="img" aria-hidden="true">{g}</svg>'

# ---------- helpers ----------
def nice_date(d):
    y, m, dd = map(int, d.split("-"))
    return date(y, m, dd).strftime("%B %-d, %Y")

def words(htmltext):
    return len(re.sub("<[^>]+>", " ", htmltext).split())

def render_links(body, prefix):
    body = re.sub(r"\[\[([a-z0-9-]+)\|([^\]]+)\]\]",
                  lambda m: f'<a href="{prefix}{m.group(1)}.html">{m.group(2)}</a>' if m.group(1) in BYSLUG else sys.exit("bad link " + m.group(1)), body)
    body = re.sub(r"\{\{(https?://[^|]+)\|([^}]+)\}\}",
                  lambda m: f'<a href="{m.group(1)}" target="_blank" rel="noopener">{m.group(2)} <span class="ext" aria-hidden="true">↗</span></a>', body)
    return body

def head(title, desc, root, canonical_path, extra="", image=None, kind="website"):
    image = image or abs_img(local(CFG["home_cover"]))
    if canonical_path == "404.html":
        seo = '<meta name="robots" content="noindex">'
    else:
        seo = f'<link rel="canonical" href="{canon_url(canonical_path)}">\n<meta property="og:url" content="{canon_url(canonical_path)}">'
    return f"""<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="{SITE}">
{seo}
<meta property="og:image" content="{html.escape(image)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{html.escape(image)}">
<link rel="icon" type="image/svg+xml" href="{root}assets/logo-icon.svg?v=13">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Comfortaa:wght@400;500;700&family=Playfair+Display:ital,wght@0,600;0,700;1,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/style.css?v=22">
<script src="{root}assets/site.js?v=4" defer></script>
{extra}
<!-- Travelpayouts -->
<script nowprocket data-noptimize="1" data-cfasync="false" data-wpfc-render="false" seraph-accel-crit="1" data-no-defer="1" data-cmp-ab="2">
  (function () {{
      var script = document.createElement("script");
      script.async = 1;
      script.setAttribute("data-cmp-ab","2");
      script.src = 'https://emrldtp.com/NDcyOTI3.js?t=472927';
      document.head.appendChild(script);
  }})();
</script>
</head>
<body data-root="{root}">
<header class="site-header">
  <div class="wrap nav">
    <a class="brand" href="{root}index.html"><img src="{root}assets/logo-icon.svg?v=13" alt="VisitingAgadir.com logo" width="52" height="37"><span>Visiting<b>Agadir</b><small>.com</small></span></a>
    <button class="burger" aria-label="Open menu" aria-expanded="false" aria-controls="menu">
      <svg class="i-open" viewBox="0 0 40 32" aria-hidden="true"><path d="M3 7 C8 3 12 11 17 7 S27 3 32 7 S37 9 37 7" /><path d="M3 16 C8 12 12 20 17 16 S27 12 32 16 S37 18 37 16" /><path d="M3 25 C8 21 12 29 17 25 S27 21 32 25 S37 27 37 25" /><circle cx="37" cy="7" r="1.6"/><circle cx="3" cy="16" r="1.6"/><circle cx="37" cy="25" r="1.6"/></svg>
      <svg class="i-close" viewBox="0 0 40 32" aria-hidden="true"><path d="M10 5 C16 12 24 20 30 27" /><path d="M30 5 C24 12 16 20 10 27" /><circle cx="20" cy="16" r="2.2"/></svg>
    </button>
    <div class="menu" id="menu">
      <nav>
        <a href="{root}index.html">Home</a>
        <a href="{root}blog.html">All posts</a>
        <a href="{root}destinations.html">Destinations</a>
        <a href="{root}about.html">About</a>
        <a href="{root}contact.html">Contact</a>
      </nav>
      <div class="search" role="search">
        <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 L21 21"/></svg>
        <input type="search" placeholder="Search the blog…" aria-label="Search the blog" autocomplete="off">
        <div class="results" hidden></div>
      </div>
    </div>
  </div>
</header>
"""

def foot(root):
    return f"""
<section class="newsletter"><svg class="wave" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true"><path d="M0 38 C180 4 360 6 540 36 S900 82 1080 42 S1320 2 1440 30 V90 H0Z" fill="#5AB0E0" opacity=".55"/><path d="M0 58 C200 28 380 32 560 54 S920 90 1100 60 S1330 34 1440 50 V90 H0Z" fill="#0077BE"/></svg><div class="sun" aria-hidden="true"></div>
  <div class="wrap">
    <h2>Get our free Souss-Massa road trip map</h2>
    <p>One email a week with new guides, budget tips and the printable map we used on our own trip.</p>
    <form onsubmit="event.preventDefault();this.innerHTML='<p class=&quot;thanks&quot;>Thanks! Check your inbox soon. 🌴</p>';">
      <input type="email" required placeholder="you@email.com" aria-label="Email address">
      <button class="btn" type="submit">Send me the map</button>
    </form>
  </div>
</section>
<footer class="site-footer"><svg class="wave" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true"><path d="M0 40 C240 90 480 0 720 40 S1200 90 1440 30 V90 H0Z" fill="#E1BF92"/></svg>
  <div class="wrap foot-grid">
    <div><a class="brand" href="{root}index.html"><img src="{root}assets/logo-icon.svg?v=13" alt="VisitingAgadir.com logo" width="45" height="32"><span>Visiting<b>Agadir</b><small>.com</small></span></a>
    <p>{TAGLINE}. Written for American travelers planning their first trip to southern Morocco.</p></div>
    <div><h4>Explore</h4><a href="{root}destinations.html">All destinations</a><a href="{root}about.html">About us</a><a href="{root}contact.html">Contact</a><a href="{root}disclosure.html">Affiliate disclosure</a></div>
    <div><h4>Follow</h4><a href="#" aria-label="Instagram">Instagram</a><a href="#" aria-label="Pinterest">Pinterest</a><a href="#" aria-label="TikTok">TikTok</a></div>
  </div>
  <p class="copy wrap">© 2026 {SITE}. Photos from Unsplash, credited on each page. Logo is original vector art.</p>
</footer>
</body>
</html>"""

def card(p, prefix, root):
    return f"""<article class="card" data-tag="{p['tag']}">
  <a href="{prefix}{p['slug']}.html" class="card-img"><img src="{img_src(p['cover'], 700)}" alt="{html.escape(p['cap'])}" loading="lazy" width="700" height="420"></a>
  <div class="card-body">
    <span class="tag">{p['tag']} · {p['city']}</span>
    <h3><a href="{prefix}{p['slug']}.html">{html.escape(p['title'])}</a></h3>
    <p>{p['excerpt']}</p>
    <time datetime="{p['date']}">{nice_date(p['date'])}</time>
  </div>
</article>"""

def write(path, text):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)

# ---------- posts ----------
chron = sorted(POSTS, key=lambda p: p["date"])
for i, p in enumerate(chron):
    root = "../"
    body = p["body"]
    if p["faq"]:
        body += '<h2>Quick answers</h2><div class="faq">' + "".join(f'<details class="faq-item"><summary><h3>{html.escape(f["q"])}</h3></summary><p>{inline_md(f["a"])}</p></details>' for f in p["faq"]) + '</div>'
    heads = []
    def _id(m):
        t = re.sub("<[^>]+>", "", m.group(1)); hid = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
        heads.append((hid, t)); return f'<h2 id="{hid}">{m.group(1)}</h2>'
    body = re.sub(r"<h2>(.*?)</h2>", _id, body)
    toc = '<details class="toc" open><summary>In this guide</summary><ol>' + "".join(f'<li><a href="#{h}">{t}</a></li>' for h, t in heads) + '</ol></details>'
    mins = max(3, round(words(p["body"]) / 200))
    prev_p = chron[i - 1] if i > 0 else None
    next_p = chron[i + 1] if i < len(chron) - 1 else None
    linked = re.findall(r'href="([a-z0-9-]+)\.html"', p["body"])
    related = [BYSLUG[s] for s in dict.fromkeys(linked) if s in BYSLUG and s != p["slug"]][:3]
    if len(related) < 3:
        related += [q for q in chron if q["slug"] != p["slug"] and q not in related][: 3 - len(related)]
    auth = [TEAM[k] for k in p["authors"]]
    byline = " and ".join(f'<a href="{root}about.html#team">{a["name"]}</a>' for a in auth)
    authorbox = '<div class="authors">' + "".join(f'<div class="author"><span class="avatar">{initials(a["name"])}</span><div><b>{a["name"]}</b><small>{a["role"]}</small><p>{a["bio"]}</p></div></div>' for a in auth) + '</div>'
    ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"], "datePublished": p["date"],
          "description": p["desc"], "author": [{"@type": "Person", "name": TEAM[k]["name"]} for k in p["authors"]], "publisher": {"@type": "Organization", "name": SITE, "url": CANON + "/", "logo": {"@type": "ImageObject", "url": CANON + "/assets/logo-512.png", "width": 512, "height": 367}}, "about": p["city"] + ", Morocco",
          "dateModified": p["updated"], "image": [abs_img(p["cover"])], "url": canon_url(f"posts/{p['slug']}.html"),
          "mainEntityOfPage": {"@type": "WebPage", "@id": canon_url(f"posts/{p['slug']}.html")}, "inLanguage": "en-US"}
    extra = f'<script type="application/ld+json">{json.dumps(ld)}</script>'
    if p["faq"]:
        fld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", inline_md(f["a"]))).strip()}} for f in p["faq"]]}
        extra += f'<script type="application/ld+json">{json.dumps(fld)}</script>'
    navs = ""
    if prev_p: navs += f'<a class="pn prev" href="{prev_p["slug"]}.html"><small>← Previous stop</small>{prev_p["city"]}</a>'
    if next_p: navs += f'<a class="pn next" href="{next_p["slug"]}.html"><small>Next stop →</small>{next_p["city"]}</a>'
    page = head(p['title'] if len(p['title']) + len(SITE) + 3 > 60 else f"{p['title']} | {SITE}", p["desc"], root, f"posts/{p['slug']}.html", extra, image=abs_img(p["cover"]), kind="article") + f"""
<main>
<figure class="post-hero"><img src="{img_src(p['cover'], 1800)}" alt="{html.escape(p['cap'])}" width="1800" height="700">{('<figcaption>' + html.escape(p['cap']) + ('. ' if p['cap'] and p['credit'] else '') + p['credit'] + '</figcaption>') if (p['cap'] or p['credit']) else ''}</figure>
<article class="wrap post">
  <nav class="crumbs"><a href="{root}index.html">Home</a> › <a href="{root}destinations.html">Souss-Massa</a> › {p['city']}</nav>
  <span class="tag">{p['tag']}</span>
  <h1>{html.escape(p['title'])}</h1>
  <p class="meta">By {byline} · <time datetime="{p['date']}">{nice_date(p['date'])}</time> · {mins} min read</p>
  <div class="layout">
    <div class="content">{toc}{body}
      {authorbox}
      <div class="share">Share this guide: <a href="#">Pinterest</a> · <a href="#">Facebook</a> · <a href="#">X</a></div>
      <div class="post-nav">{navs}</div>
    </div>
    <aside class="sidebar">
      <div class="box plan"><h4>Plan your trip</h4>
        <p class="small">Some links are affiliate links: we may earn a small commission at no cost to you.</p>
        <a class="aff" href="https://booking.tpk.ro/7dUAsPni" target="_blank" rel="sponsored nofollow noopener"><img src="https://images.unsplash.com/photo-1739875136857-deb6e631bf45?auto=format&fit=crop&w=600&h=360&q=70" alt="Hotel pool with palm trees in Agadir" loading="lazy"><b>Where to stay</b><span>Hotels, riads and surf houses</span><em class="btn">Find hotels on Booking.com</em></a>
        <a class="aff" href="https://getyourguide.tpk.ro/iUBHX1DG" target="_blank" rel="sponsored nofollow noopener"><img src="https://images.unsplash.com/photo-1560603350-a77c83db4d85?auto=format&fit=crop&w=600&h=360&q=70" alt="Camel ride on the beach in Agadir" loading="lazy"><b>Things to do</b><span>Day trips, surf lessons and tours</span><em class="btn">Book tours on GetYourGuide</em></a>
        <a class="aff" href="https://insubuy.tpk.ro/CPw1fY7d" target="_blank" rel="sponsored nofollow noopener"><img src="https://images.unsplash.com/photo-1655722724447-2d2a3071e7f8?auto=format&fit=crop&w=600&h=360&q=70" alt="US passports with boarding passes" loading="lazy"><b>Travel insurance</b><span>Coverage for US travelers</span><em class="btn">Get travel insurance</em></a></div>
      <div class="box"><h4>Quick facts</h4><ul class="facts"><li><b>Region:</b> Souss-Massa</li><li><b>Currency:</b> Moroccan dirham (MAD)</li><li><b>Languages:</b> Arabic, Tashelhit (Amazigh), French</li><li><b>Nearest airport:</b> Agadir (AGA)</li></ul></div>
    </aside>
  </div>
</article>
<section class="wrap related"><h2>Keep exploring the region</h2><div class="grid">{''.join(card(q, '', root) for q in related)}</div></section>
</main>""" + foot(root)
    write(f"posts/{p['slug']}.html", page)

# ---------- home ----------
root = ""
featured = POSTS[0]
home = head(f"{SITE} | Agadir & Souss-Massa Travel Blog", "A simple, friendly Morocco travel blog for American travelers: guides to Agadir, Taghazout, Taroudant, Tiznit, Tafraoute and the whole Souss-Massa region.", root, "index.html") + f"""
<main>
<section class="hero">
  <div class="hero-art"><video autoplay muted loop playsinline preload="metadata" poster="{img_src(CFG['home_cover'], 1600)}" aria-hidden="true"><source src="https://assets.mixkit.co/videos/1002/1002-720.mp4" type="video/mp4"><source src="https://assets.mixkit.co/videos/1002/1002-360.mp4" type="video/mp4"></video></div><svg class="hero-wave" viewBox="0 0 1440 80" preserveAspectRatio="none" aria-hidden="true"><path d="M0 40 C240 0 480 80 720 40 S1200 0 1440 40 V80 H0Z" fill="#fff"/></svg><p class="hero-credit">Video: <a href="https://mixkit.co/free-stock-video/surfer-walking-toward-the-ocean-at-sunset-1002/" target="_blank" rel="noopener">Mixkit</a></p>
  <div class="hero-text wrap">
    <h1>Discover the <em>sunny</em> south of Morocco</h1>
    <p>Beaches, surf villages, walled cities and desert oases. Simple, honest guides to Agadir and the Souss-Massa region for travelers from the US.</p>
    <a class="btn" href="posts/agadir-first-timers-guide.html">Start with Agadir</a>
  </div>
</section>
<section class="wrap intro">
  <div><h2>Why Souss-Massa?</h2><p>Most Americans head straight to Marrakech. We think they're missing out. The Souss-Massa region has 300+ sunny days a year, an Atlantic coastline made for surfing, argan forests, and towns where you'll still be the only tourist on the street. Every guide on this blog links to the next stop, so you can build your own road trip.</p></div>
  <ul class="stats"><li><b>{len(POSTS)}</b>destinations</li><li><b>1</b>region</li><li><b>∞</b>mint tea</li></ul>
</section>
<section class="wrap"><h2>Latest stories</h2><div class="grid">{''.join(card(p, 'posts/', root) for p in POSTS)}</div></section>
</main>""" + foot(root)
write("index.html", home)

# ---------- destinations (map-like route list) ----------
dest = head(f"Destinations | {SITE}", "All VisitingAgadir.com destinations in the Souss-Massa region of Morocco, in road-trip order from Imsouane to Tata.", root, "destinations.html") + """
<main class="wrap page">
<h1>Souss-Massa destinations</h1>
<p class="lead">Our suggested road trip order, from the surf coast north of Agadir to the desert oasis of Tata. Click any stop to read the full guide.</p>
<ol class="route">""" + "".join(
    f'<li><a href="posts/{BYSLUG[s]["slug"]}.html"><b>{BYSLUG[s]["city"]}</b><span>{BYSLUG[s]["excerpt"]}</span></a></li>'
    for s in [x for x in CFG["route"] if x in BYSLUG] + [p["slug"] for p in sorted(POSTS, key=lambda q: q["date"]) if p["slug"] not in CFG["route"]]) + """</ol>
</main>""" + foot(root)
write("destinations.html", dest)

about = head(f"About | {SITE}", "About VisitingAgadir.com, a travel blog about Agadir and the Souss-Massa region of Morocco for American travelers.", root, "about.html") + """
<main class="wrap page narrow">
<h1>Hi, we're VisitingAgadir.com 👋</h1>
<p class="lead">We're a small team of Moroccan students who love showing people the parts of our country that don't make it into most travel guides.</p>
<p>Every year, more Americans visit Morocco, but most of them follow the same route: Marrakech, the desert, maybe Fes. We started this blog to share the sunny south, especially Agadir and the Souss-Massa region, where we've spent our summers, surf trips and family weekends.</p>
<h2>What you'll find here</h2>
<ul><li>Simple, practical guides to towns and cities in one region, so you can plan a real road trip</li><li>Honest tips on getting around, costs and local customs</li><li>Links to trusted sources, like the US State Department and official tourism sites</li></ul>
<h2>Who this blog is for</h2>
<p>First-time visitors from the United States who want an easy, relaxed trip, with a mix of beaches, culture and nature.</p>
<h2 id="team">Meet the team</h2>
<p>VisitingAgadir.com is written and run by four friends who love the Souss-Massa coast.</p>
<div class="team">""" + "".join(f'<div class="member"><span class="avatar big">{initials(m["name"])}</span><b>{m["name"]}</b><small>{m["role"]}</small><p>{m["bio"]}</p></div>' for m in TEAM.values()) + """</div>
<h2>Work with us</h2>
<p>We partner with local guesthouses, guides and tour companies we trust. See our <a href="disclosure.html">affiliate disclosure</a> or <a href="contact.html">get in touch</a>.</p>
</main>""" + foot(root)
write("about.html", about)

contact = head(f"Contact | {SITE}", "Contact the VisitingAgadir team with questions about traveling to Agadir and southern Morocco.", root, "contact.html") + """
<main class="wrap page narrow">
<h1>Say hello</h1>
<p class="lead">Planning a trip to southern Morocco and have a question? Send us a message and we'll do our best to help.</p>
<form class="contact" onsubmit="event.preventDefault();this.innerHTML='<p class=&quot;thanks&quot;>Message sent. Shukran! We\\'ll reply soon.</p>';">
<label>Name<input required></label><label>Email<input type="email" required></label><label>Your question<textarea rows="5" required></textarea></label><button class="btn" type="submit">Send message</button>
</form>
</main>""" + foot(root)
write("contact.html", contact)

disc = head(f"Affiliate disclosure | {SITE}", "How VisitingAgadir.com makes money: affiliate links, display ads and digital products.", root, "disclosure.html") + """
<main class="wrap page narrow">
<h1>Affiliate disclosure</h1>
<p>VisitingAgadir.com is free to read. To keep it running, some links on this site are affiliate links. If you book a hotel, tour or insurance through them, we may earn a small commission at no extra cost to you.</p>
<p>We only recommend places and services we would use ourselves. We may also show display ads and sell digital products, like our printable Souss-Massa road trip planner.</p>
</main>""" + foot(root)
write("disclosure.html", disc)

write("404.html", head(f"Page not found | {SITE}", "Page not found.", BASE, "404.html") + '<main class="wrap page narrow"><h1>Lost in the souk?</h1><p>This page doesn\'t exist. <a href="./index.html">Head back home</a>.</p></main>' + foot(BASE))

# ---------- all posts ----------
tags = sorted({p["tag"] for p in POSTS})
chips = '<button class="chip on" data-filter="all">All</button>' + "".join(f'<button class="chip" data-filter="{t}">{t}</button>' for t in tags)
blog = head(f"All posts | {SITE}", "Every VisitingAgadir.com travel guide in one place: Agadir, Taghazout, Imsouane, Taroudant, Tiznit, Tafraoute, Tata and more.", root, "blog.html") + f"""
<main class="wrap page">
<h1>All posts</h1>
<p class="lead">{len(POSTS)} guides to Agadir and the Souss-Massa region, newest first. Filter by type of trip or use the search at the top.</p>
<div class="chips">{chips}</div>
<div class="grid" id="all-posts">{''.join(card(p, 'posts/', root) for p in POSTS)}</div>
</main>""" + foot(root)
write("blog.html", blog)

# ---------- search index ----------
def plain(h): return re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", h)).strip()
idx = [dict(t=p["title"], c=p["city"], g=p["tag"], e=p["excerpt"], d=nice_date(p["date"]), a=", ".join(TEAM[k]["name"] for k in p["authors"]), u=f"posts/{p['slug']}.html", x=plain(re.sub(r"</(h2|h3|li)>", ". ", p["body"]))) for p in POSTS]
idx += [dict(t="All destinations", c="Souss-Massa", g="Page", e="Our road-trip route through the whole region, stop by stop.", d="", a="", u="destinations.html", x=" ".join(p["city"] for p in POSTS)),
        dict(t="About us & the team", c="", g="Page", e="Who writes VisitingAgadir.com.", d="", a="", u="about.html", x=" ".join(m["name"]+" "+m["role"] for m in TEAM.values())),
        dict(t="Contact", c="", g="Page", e="Ask us a question about your trip.", d="", a="", u="contact.html", x="contact email question help")]
write("assets/search.json", json.dumps(idx, ensure_ascii=False))

# ---------- assets ----------
for f in ("style.css", "site.js", "logo-icon.svg", "logo-512.png"):
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    shutil.copy(os.path.join(HERE, "static", f), os.path.join(OUT, "assets", f))
LOGO_ICON = open(os.path.join(HERE, "static", "logo-icon.svg")).read()
write("assets/logo.svg", LOGO_ICON.replace('viewBox="0 31 120 86"', 'viewBox="0 31 600 86"').replace("</svg>", '<text x="128" y="92" font-family="Comfortaa, sans-serif" font-size="52" font-weight="700" fill="#111111">Visiting<tspan fill="#0077BE">Agadir</tspan><tspan font-size="30" fill="#555">.com</tspan></text></svg>'))
# admin dashboard and uploaded media
shutil.copytree(os.path.join(REPO, "src", "admin"), os.path.join(OUT, "admin"), dirs_exist_ok=True)
up = os.path.join(REPO, "images")
if os.path.isdir(up) and os.path.abspath(up) != os.path.abspath(os.path.join(OUT, "images")):
    shutil.copytree(up, os.path.join(OUT, "images"), dirs_exist_ok=True)
write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /admin/\nSitemap: {SITE_URL}/sitemap.xml\n")
urls = ["index.html", "blog.html", "destinations.html", "about.html", "contact.html"] + [f"posts/{p['slug']}.html" for p in POSTS]
lastmod = {f"posts/{p['slug']}.html": p["updated"] for p in POSTS}
newest = max(p["updated"] for p in POSTS)
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      "".join(f"  <url><loc>{SITE_URL}/{"" if u == "index.html" else u}</loc><lastmod>{lastmod.get(u, newest)}</lastmod></url>\n" for u in urls) + "</urlset>\n")
write(".nojekyll", "")
if args.htaccess:
    write(".htaccess", """ErrorDocument 404 /404.html
RewriteEngine On
RewriteCond %{HTTP_HOST} ^www\\.(.+)$ [NC]
RewriteRule ^ https://%1%{REQUEST_URI} [L,R=301]
RewriteCond %{HTTPS} off
RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
<IfModule mod_expires.c>
ExpiresActive On
ExpiresByType text/css "access plus 7 days"
ExpiresByType application/javascript "access plus 7 days"
ExpiresByType image/svg+xml "access plus 30 days"
</IfModule>
""")
print("built", len(POSTS), "posts into", OUT)
