#!/usr/bin/env python3
"""Build the Doody Paws static site into docs/ (served by GitHub Pages).

Usage:
  python build.py                      # production build for doodypaws.com
  python build.py --preview URL        # build for a preview URL such as
                                       # https://user.github.io/doodypaws
Content lives in content/guides/*.html and content/pages/*.html. Each file
starts with a <!--meta {json} --> comment followed by an HTML fragment.
Affiliate links are written as {{aff:key}} and resolved from data/links.*.json.
Settings (Amazon tag, GA4 id, AdSense id...) live in config.json.
"""
import datetime
import hashlib
import html
import json
import os
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

sys.path.insert(0, str(Path(__file__).resolve().parent / "tools"))
from make_product_art import MAIN_LABEL as ART_LABEL  # noqa: E402
from product_art_rules import art_for  # noqa: E402
import make_og  # noqa: E402

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))

if "--preview" in sys.argv:
    preview = sys.argv[sys.argv.index("--preview") + 1].rstrip("/")
    CFG["base_url"] = preview
    CFG["base_path"] = urlparse(preview).path.rstrip("/")
    CFG["custom_domain"] = ""

BASE_URL = CFG["base_url"].rstrip("/")
BASE_PATH = CFG.get("base_path", "").rstrip("/")
SITE = CFG["site_name"]
CATEGORIES = [
    ("Health", "health", "What your dog's poop says about their health, and when to call the vet."),
    ("Yard", "yard", "Cleanup schedules, disposal and keeping a poop-free lawn."),
    ("Puppies", "puppies", "Potty training, crate training and what's normal for a new puppy."),
    ("Gear", "gear", "Bags, scoopers and tools worth buying, and what to skip."),
    ("Services", "services", "Pooper scooper services: what they cost and how to pick one."),
]
CAT_SLUG = {name: slug for name, slug, _ in CATEGORIES}
SHORT_RE = re.compile(r"<p><strong>(?:The )?[Ss]hort answer:?</strong>:?\s*((?:<[^>]+>)*[\"'“]?)(\w)")
ALLOWED_TAGS = {"p", "h2", "h3", "ul", "ol", "li", "strong", "em", "a", "table", "thead",
                "tbody", "tr", "th", "td", "blockquote", "br", "div", "span", "code",
                "figure", "figcaption", "img", "s"}
META_RE = re.compile(r"^\s*<!--meta\s*(\{.*?\})\s*-->", re.S)
AFF_RE = re.compile(r"\{\{aff:([a-z0-9-]+)\}\}")
# {{gear:key|Short label|One-line note}} becomes a small product card (with a photo when the link has "image")
DEALS_LIVE = False
GEAR_RE = re.compile(r"\{\{gear:([a-z0-9-]+)\|([^|}]+)\|([^}]+)\}\}")
PICK_RE = re.compile(r'(<div class="pick">\s*<h3>.*?</h3>)(.*?</div>)', re.S)
H2_RE = re.compile(r"<h2>(.*?)</h2>", re.S)
TAG_RE = re.compile(r"<\s*([a-zA-Z0-9]+)")
WARNINGS = []


def esc(s):
    return html.escape(str(s), quote=True)


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def fmt_date(d):
    return datetime.date.fromisoformat(d).strftime("%b %d, %Y").replace(" 0", " ")


# ---------------------------------------------------------------- content
def read_meta_file(f):
    raw = f.read_text(encoding="utf-8")
    m = META_RE.match(raw)
    if not m:
        sys.exit(f"{f.name}: missing <!--meta {{...}} --> header")
    meta = json.loads(m.group(1))
    meta["slug"] = f.stem
    meta["body"] = raw[m.end():].strip()
    return meta


def load_guides():
    guides = []
    for f in sorted((ROOT / "content" / "guides").glob("*.html")):
        g = read_meta_file(f)
        for key in ("title", "description", "summary", "category", "date"):
            if key not in g:
                sys.exit(f"{f.name}: meta is missing '{key}'")
        if g["category"] not in CAT_SLUG:
            sys.exit(f"{f.name}: unknown category {g['category']}")
        if g.get("draft") or f.stem in os.environ.get("HOLD_GUIDES", "").split(","):  # HOLD_GUIDES: slugs still in fact-check
            continue
        g.setdefault("updated", g["date"])
        g.setdefault("reading_minutes", max(3, round(len(strip_tags(g["body"]).split()) / 230)))
        guides.append(g)
    guides.sort(key=lambda g: (g["date"], g["title"]), reverse=True)
    return guides


def load_links():
    links = {}
    for f in sorted((ROOT / "data").glob("links.*.json")):
        for k, v in json.loads(f.read_text(encoding="utf-8")).items():
            if k in links and links[k]["url"] != v["url"]:
                WARNINGS.append(f"duplicate affiliate key '{k}' in {f.name}")
            v["guide"] = f.stem.split(".", 1)[1]
            links[k] = v
    apply_amazon(links)
    return links


def apply_amazon(links):
    # Attach live Creators API data (photo, price, deal) from tools/amazon_sync.py, if it's recent.
    f = ROOT / "data" / "amazon.json"
    if not f.exists():
        return
    data = json.loads(f.read_text(encoding="utf-8"))
    try:
        age = datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(
            data["fetched"].replace("Z", "+00:00"))
    except (KeyError, ValueError):
        return
    if age > datetime.timedelta(hours=24):
        WARNINGS.append("data/amazon.json is over 24 hours old; prices and photos left off")
        return
    for v in links.values():
        rec = data.get("items", {}).get(v.get("asin") or "")
        if rec:
            v["live"] = rec
            if rec.get("image"):
                v["image"] = rec["image"]


def fmt_ts(ts):
    d = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))
    return f"{d.strftime('%b')} {d.day}, {d.year}, {d.strftime('%I:%M %p').lstrip('0')} UTC"


def price_html(v):
    # Amazon price line with the required as-of time. Pages hide it once it's 24 hours old.
    live = v.get("live") or {}
    if not live.get("price") or not live.get("available", True):
        return ""
    bits = [f'<span class="price">{esc(live["price"])}</span>']
    if live.get("savings_pct") and live.get("was"):
        bits.append(f'<s class="was">{esc(live["was"])}</s><span class="save">Save {int(live["savings_pct"])}%</span>')
    if live.get("deal"):
        bits.append(f'<span class="deal-badge">{esc(live["deal"])}</span>')
    return (f'<p class="price-line" data-ts="{esc(live["fetched"])}">{" ".join(bits)}'
            f'<span class="asof">Amazon price as of {fmt_ts(live["fetched"])}. '
            f'<a href="/affiliate-disclosure/#prices">Details</a></span></p>')


def has_deal(v):
    live = v.get("live") or {}
    return bool(live.get("price") and live.get("available", True) and (live.get("deal") or live.get("savings_pct")))


def link_url(v):
    # Live API links are used as-is (Amazon asks that their parameters aren't edited).
    # A link with an "asin" goes straight to the product page; otherwise use its url.
    if (v.get("live") or {}).get("url"):
        return v["live"]["url"]
    if v.get("asin"):
        return f"https://www.amazon.com/dp/{v['asin']}"
    return v["url"]


def product_img(v, cls):
    # "image" must come from Amazon's Creators API (or another licensed source), never a copied file.
    if not v.get("image"):
        # Until then, a generic drawing of the product type (never a brand's packaging).
        art = art_for(v.get("name", "")) if v else None
        if not art:
            return ""
        return (f'<img class="{cls} art" src="/assets/img/products/{art}.svg" '
                f'alt="Illustration: {esc(ART_LABEL[art])}" loading="lazy" width="160" height="160">')
    return (f'<img class="{cls}" src="{esc(v["image"])}" alt="{esc(v["name"])}" '
            f'loading="lazy" width="160" height="160">')


def tag_url(url):
    tag = CFG.get("amazon_tag")
    p = urlparse(url)
    if not tag or "amazon." not in p.netloc:
        return url
    q = [(k, v) for k, v in parse_qsl(p.query) if k != "tag"] + [("tag", tag)]
    return urlunparse(p._replace(query=urlencode(q)))


def prepare_body(g, links):
    body = g["body"]

    def aff(m):
        k = m.group(1)
        if k not in links:
            sys.exit(f"{g['slug']}: unknown affiliate key '{k}' (add it to data/links.*.json)")
        v = links[k]
        return esc(v["live"]["url"] if (v.get("live") or {}).get("url") else tag_url(link_url(v)))

    def gear(m):
        k, label, note = m.groups()
        if k not in links:
            sys.exit(f"{g['slug']}: unknown affiliate key '{k}' (add it to data/links.*.json)")
        return (f'<div class="gear-item">{product_img(links[k], "gear-img")}'
                f'<p class="gear-label">{label.strip()}</p><p class="gear-name">{esc(links[k]["name"])}</p>'
                f'<p class="gear-note">{note.strip()}</p>{price_html(links[k])}'
                f'<a class="btn btn-sm" href="{{{{aff:{k}}}}}" rel="sponsored nofollow noopener" target="_blank">'
                f'Check price on Amazon</a></div>')

    body = GEAR_RE.sub(gear, body)

    def pick_img(m):
        k = AFF_RE.search(m.group(0))
        v = links.get(k.group(1), {}) if k else {}
        extra = product_img(v, "pick-img") + price_html(v)
        return m.group(1) + extra + m.group(2) if extra else m.group(0)

    body = PICK_RE.sub(pick_img, body)

    if AFF_RE.search(body) and "commission" not in body[:600]:
        body = ('<div class="callout"><p>Doody Paws may earn a commission if you buy through links on this page, '
                'at no extra cost to you.</p></div>' + "\n") + body
    body = AFF_RE.sub(aff, body)
    body = SHORT_RE.sub(lambda m: f'<p class="short-answer"><strong>The short answer</strong> {m.group(1)}{m.group(2).upper()}',
                        body, count=1)
    if 'class="short-answer"' not in body and "city" not in g:  # guides that open with the answer but don't label it
        body = re.sub(r'<p>(?!Doody Paws may earn)', '<p class="short-answer"><strong>The short answer</strong> ', body, count=1)
    # the commission note is a quiet line, not a highlighted box
    body = re.sub(r'<div class="callout">(\s*<p>(?:(?!</div>).){0,400}?commission(?:(?!</div>).)*</div>)', r'<div class="disclosure">\1', body, count=1, flags=re.S)
    # any hand-written Amazon link (e.g. in Sources) also gets the tag and rel=sponsored
    def tag_any(m):
        a = m.group(0)
        if 'tag=' in a:
            return a
        a = re.sub(r'href="([^"]+)"', lambda h: 'href="' + esc(tag_url(h.group(1))) + '"', a, count=1)
        return re.sub(r'rel="noopener"', 'rel="sponsored nofollow noopener"', a, count=1)
    body = re.sub(r'<a [^>]*href="https://(?:www\.)?amazon\.com/[^>]*>', tag_any, body)
    for tag in set(t.lower() for t in TAG_RE.findall(body)):
        if tag not in ALLOWED_TAGS:
            WARNINGS.append(f"{g['slug']}: unexpected <{tag}> tag")
    toc, seen = [], set()

    def h2(m):
        text = m.group(1)
        base = re.sub(r"[^a-z0-9]+", "-", strip_tags(text).lower()).strip("-") or "section"
        i, n = base, 2
        while i in seen:
            i, n = f"{base}-{n}", n + 1
        seen.add(i)
        toc.append((i, strip_tags(text)))
        return f'<h2 id="{i}">{text}</h2>'

    body = H2_RE.sub(h2, body)
    # Wrap every table (with or without attributes) so the open and close always pair up.
    body = re.sub(r"<table\b", '<div class="table-wrap"><table', body).replace("</table>", "</table></div>")
    return body, toc


# ---------------------------------------------------------------- layout
def icon(slug):
    """The category's drawing (tools/make_scenes.py)."""
    return f'<img class="spot" src="/assets/img/scene/spot-{slug}.svg" alt="" width="120" height="100">'


def scene(name):
    """Inline a scene so its lettering can use the site fonts."""
    return (ROOT / "static" / "img" / "scene" / f"{name}.svg").read_text(encoding="utf-8").strip()



PAW = ('<svg class="paw" viewBox="0 0 64 64" aria-hidden="true"><g fill="currentColor">'
       '<ellipse cx="18" cy="22" rx="6" ry="8"/><ellipse cx="30" cy="14" rx="6" ry="8"/>'
       '<ellipse cx="44" cy="16" rx="6" ry="8"/><ellipse cx="53" cy="29" rx="5.5" ry="7.5" transform="rotate(20 53 29)"/>'
       '<path d="M33 30c-9 0-17 9-17 17 0 6 5 9 10 8 3-.6 5-2 7-2s4 1.4 7 2c5 1 10-2 10-8 0-8-8-17-17-17z"/></g></svg>')

LOGO = '<svg class="paw logo" viewBox="0 0 64 64" aria-hidden="true"><g transform="translate(-9.04 -3.62) scale(1.14)"><g fill="currentColor"><ellipse cx="18" cy="22" rx="6" ry="8"/><ellipse cx="30" cy="14" rx="6" ry="8"/><ellipse cx="44" cy="16" rx="6" ry="8"/><ellipse cx="53" cy="29" rx="5.5" ry="7.5" transform="rotate(20 53 29)"/><path d="M33 28.5c-10.5 0-19 9.5-19 18.5 0 6.5 5.5 10 11 9 3.2-.6 5.6-2.2 8-2.2s4.8 1.6 8 2.2c5.5 1 11-2.5 11-9 0-9-8.5-18.5-19-18.5z"/></g><g fill="#fff" stroke="#fff" opacity=".9"><ellipse cx="15.6" cy="18.6" rx="1.7" ry="2.8" transform="rotate(-18 15.6 18.6)"/><ellipse cx="27.6" cy="10.6" rx="1.7" ry="2.8" transform="rotate(-14 27.6 10.6)"/><ellipse cx="41.6" cy="12.6" rx="1.7" ry="2.8" transform="rotate(-10 41.6 12.6)"/><ellipse cx="50.6" cy="25.4" rx="1.5" ry="2.5" transform="rotate(10 50.6 25.4)"/><path d="M20.2 41.5c1.6-4.4 5.6-8.6 10.4-9.6" fill="none" stroke-width="2" stroke-linecap="round"/></g><g fill="#fff"></g></g></svg>'

with open(ROOT / "static" / "style.css", "rb") as fh:
    CSS_VER = hashlib.md5(fh.read()).hexdigest()[:8]


def head_extras():
    out = []
    if CFG.get("google_site_verification"):
        out.append(f'<meta name="google-site-verification" content="{esc(CFG["google_site_verification"])}">')
    if CFG.get("bing_site_verification"):
        out.append(f'<meta name="msvalidate.01" content="{esc(CFG["bing_site_verification"])}">')
    if CFG.get("ga4_id"):
        gid = esc(CFG["ga4_id"])
        out.append(f'<script async src="https://www.googletagmanager.com/gtag/js?id={gid}"></script>')
        out.append("<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
                   f"gtag('js',new Date());gtag('config','{gid}');"
                   "document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[rel~=\"sponsored\"]');"
                   "if(a){gtag('event','affiliate_click',{link_url:a.href,link_text:a.textContent.trim().slice(0,80)});}});</script>")
    out.append("<script>document.addEventListener('DOMContentLoaded',function(){"
               "document.querySelectorAll('[data-ts]').forEach(function(el){"
               "if(Date.now()-Date.parse(el.getAttribute('data-ts'))>864e5)el.remove();});});</script>")
    if CFG.get("adsense_client"):
        out.append('<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client='
                   f'{esc(CFG["adsense_client"])}" crossorigin="anonymous"></script>')
    return "\n".join(out)


def disclosure_line():
    if CFG.get("amazon_tag"):
        return "As an Amazon Associate, Doody Paws earns from qualifying purchases."
    return "Some links on Doody Paws may earn us a commission, at no extra cost to you."



def faq_ld(body):
    """FAQPage JSON-LD from a guide's FAQ section (h3 questions, following paragraphs as answers)."""
    m = re.search(r'<h2[^>]*>\s*(?:FAQ|Frequently asked questions)\s*</h2>(.*?)(?=<h2|\Z)', body, re.S | re.I)
    if not m:
        return None
    items = []
    for q, rest in re.findall(r'<h3[^>]*>(.*?)</h3>(.*?)(?=<h3|\Z)', m.group(1), re.S):
        blocks = []
        for b in re.findall(r'<(?:p|ul|ol)\b.*?</(?:p|ul|ol)>|<div\b', rest, re.S):
            if b.startswith('<div') or b.startswith('<p><strong>'):
                break
            blocks.append(b)
        text = lambda h: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()
        ans = " ".join(text(b) for b in blocks)
        ans = re.sub(r' ([.,;:!?)])', r'\1', ans)
        if text(q) and ans:
            items.append({"@type": "Question", "name": text(q),
                          "acceptedAnswer": {"@type": "Answer", "text": ans}})
    if len(items) < 2:
        return None
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": items}

def page(path, title, description, main, *, og_type="website", jsonld=None, noindex=False, body_class="",
         og_image="/assets/og.png"):
    url = BASE_URL + path
    full_title = f"{title} | {SITE}" if title != SITE else f"{SITE}: {CFG['tagline']}"
    ld = ""
    if jsonld:
        ld = "\n".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in jsonld)
    nav = "".join(f'<a href="/guides/#{s}">{n}</a>' for n, s, _ in CATEGORIES)
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(url)}">
{'<meta name="robots" content="noindex">' if noindex else ''}
<meta property="og:site_name" content="{esc(SITE)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(url)}">
<meta property="og:type" content="{og_type}">
<meta property="og:image" content="{BASE_URL}{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(title)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#2e6b4f">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="{esc(SITE)}" href="/feed.xml">
<link rel="preload" href="/assets/fonts/atkinson-next-plain-zero-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/bricolage-grotesque-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/fredoka-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css?v={CSS_VER}">
{head_extras()}
{ld}
</head>
<body class="{body_class}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/" aria-label="Doody Paws home">{LOGO}<span class="brand-text"><span class="brand-name">Doody Paws</span><span class="brand-slogan">{esc(CFG.get("slogan", ""))}</span></span></a>
    <nav class="nav" aria-label="Topics">{nav}<a class="nav-all" href="/guides/">All guides</a></nav>
  </div>
</header>
<main id="main">
{main}
</main>
<footer class="site-footer">
  <div class="wrap footer-inner">
    <div>
      <a class="brand brand-small" href="/">{LOGO}<span>Doody Paws</span></a>
      <p class="footer-slogan">{esc(CFG.get("slogan", ""))}</p>
      <p class="muted">{esc(CFG['tagline'])}. Researched guides for dog owners who'd rather not step in it.</p>
    </div>
    <nav class="footer-links" aria-label="Site">
      <a href="/guides/">All guides</a>{'<a href="/quote/">Find a scooper</a>' if CFG.get("contact_email") else ''}{'<a href="/deals/">Deals</a>' if DEALS_LIVE else ''}<a href="/pooper-scooper-services/">Services by city</a><a href="/about/">About</a>
      <a href="/affiliate-disclosure/">Affiliate disclosure</a><a href="/privacy/">Privacy</a>
    </nav>
  </div>
  <div class="wrap fine">
    <p>{disclosure_line()} Doody Paws is not a veterinary service; for health concerns, call your vet.</p>
    <p>&copy; {datetime.date.today().year} Doody Paws</p>
  </div>
</footer>
</body>
</html>
"""
    if BASE_PATH:
        doc = re.sub(r'(href|src)="/(?!/)', lambda m: f'{m.group(1)}="{BASE_PATH}/', doc)
    return doc


CARD_ART_DEFAULT = {"Health": "poop-lens", "Yard": "lawn", "Puppies": "puppy", "Gear": "bags", "Services": "truck"}
CARD_ART_OVERRIDE = {  # where the first product link isn't the best picture of the topic
    "pooper-scooper-service-cost": "price-tag", "how-to-start-a-pooper-scooper-business": "truck",
    "questions-to-ask-a-pooper-scooper-company": "truck", "pooper-scooper-service-vs-diy": "jaw-scooper",
    "how-to-dispose-of-dog-poop": "trash-can", "dog-poop-color-chart": "poop-lens",
    "mucus-in-dog-poop": "poop-lens", "blood-in-dog-poop": "poop-lens", "worms-in-dog-poop": "poop-lens",
    "white-specks-in-dog-poop": "poop-lens", "why-do-dogs-eat-poop": "pile", "dog-diarrhea": "pile",
    "how-often-to-pick-up-dog-poop": "pile", "is-dog-poop-bad-for-grass": "pile",
    "best-dog-doors": "dog-door", "dog-poop-laws": "law-sign", "giardia-in-dogs": "germ", "can-you-get-sick-from-dog-poop": "germ",
    "potty-trained-dog-having-accidents": "puddle", "dog-incontinence": "puddle", "dog-poop-in-snow-winter-cleanup": "snow",
    "best-training-treats-for-potty-training": "treats", "best-dog-food-for-firm-stools": "food-bag", "why-is-my-dog-scooting": "dog",
    "best-itch-relief-for-dogs": "shampoo", "best-indoor-dog-potty": "potty", "dog-allergies": "dog",
    "how-to-potty-train-a-puppy": "puppy", "how-often-do-puppies-poop": "puppy", "why-is-my-puppy-pooping-so-much": "puppy", "best-dog-food-for-sensitive-stomachs": "food-bag",
}
AFF_KEY_RE = re.compile(r"\{\{aff:([^}]+)\}\}")


def pick_card_art(g, links):
    """A product-type drawing for the card thumbnail: override, else first product link, else category."""
    art = CARD_ART_OVERRIDE.get(g["slug"])
    if not art:
        for key in AFF_KEY_RE.findall(g.get("body", "")):
            art = art_for(links.get(key, {}).get("name", ""))
            if art:
                break
    art = art or CARD_ART_DEFAULT.get(g["category"], "bags")
    return art if (ROOT / "static" / "img" / "products" / f"{art}.svg").exists() else None


def card_thumb(art, cat_slug):
    if not art:
        return ""
    return (f'<span class="card-thumb thumb-{cat_slug}" aria-hidden="true">'
            f'<img src="/assets/img/products/{art}.svg" alt="" loading="lazy" width="96" height="96"></span>')


def head_art(art):
    return (f'<img class="head-art" src="/assets/img/products/{art}.svg" alt="" width="200" height="200">' if art else "")


def band(title, lede, tint, art):
    """The tinted header strip used on index and standalone pages."""
    return (f'<header class="article-head head-{tint}{"" if art else " no-art"}">{head_art(art)}<div class="head-text"><h1>{esc(title)}</h1>'
            + (f'<p class="lede">{esc(lede)}</p>' if lede else "") + '</div></header>')


def card(g):
    s = CAT_SLUG[g["category"]]
    return (f'<a class="card" href="/guides/{g["slug"]}/">{card_thumb(g.get("art"), s)}'
            f'<span class="tag tag-{s}">{esc(g["category"])}</span>'
            f'<h3>{esc(g["title"])}</h3><p>{esc(g["summary"])}</p>'
            f'<span class="card-meta">{g["reading_minutes"]} min read</span></a>')


def write(path, text):
    target = OUT / path.lstrip("/")
    if path.endswith("/"):
        target = target / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- pages
def org_ld():
    return {"@type": "Organization", "name": SITE, "url": BASE_URL + "/",
            "logo": {"@type": "ImageObject", "url": BASE_URL + "/assets/logo-512.png"}}


def build_home(guides):
    tiles = "".join(
        f'<a class="tile tile-{s}" href="/guides/#{s}">{icon(s)}<h3>{n}</h3><p>{esc(d)}</p></a>'
        for n, s, d in CATEGORIES)
    featured = next((g for g in guides if g["slug"] == "dog-poop-color-chart"), guides[0] if guides else None)
    feat_html = ""
    pile = lambda c, hi, name: (f'<span><svg viewBox="-54 -72 108 78" aria-hidden="true">'
                                f'<path d="M-36 0 C-48 -2 -46 -22 -30 -22 C-38 -36 -22 -42 -14 -40 C-20 -54 0 -54 4 -66 '
                                f'C14 -60 18 -48 12 -40 C26 -42 34 -32 28 -22 C46 -22 48 -2 36 0 Z" fill="{c}" stroke="#1f2a24" '
                                f'stroke-width="3.5" stroke-linejoin="round"/><path d="M-26 -11 C-16 -7 2 -7 12 -11 M-15 -30 C-8 -27 2 -27 9 -31" '
                                f'fill="none" stroke="{hi}" stroke-width="4" stroke-linecap="round"/></svg>{name}</span>')
    piles = "".join(pile(*x) for x in (("#7a5232", "#a87a52", "Normal"), ("#2a2421", "#5a504b", "Black"), ("#b8322a", "#df7b70", "Red"),
                                       ("#d9a53f", "#f3d58c", "Yellow"), ("#4f7a3a", "#86ad70", "Green"), ("#9a9a92", "#c9c9c2", "Grey")))
    if featured:
        feat_html = f"""<section class="wrap feature">
  <div><h2>{esc(featured['title'])}</h2><p>{esc(featured['summary'])}</p>
  <a class="btn" href="/guides/{featured['slug']}/">Read the guide</a></div>
  <div class="swatches" aria-hidden="true">{piles}</div>
</section>"""
    cards = "".join(card(g) for g in guides[:6])
    main = f"""<section class="hero">
  <div class="wrap hero-inner">
    <div>
      <h1>The <span class="nobr">no-nonsense</span> guide to dog poop.</h1>
      <p class="lede">What it says about your dog's health, how to keep your yard clean, and the gear and services that make the job easier.</p>
      <div class="actions"><a class="btn" href="/guides/dog-poop-color-chart/">Check the poop color chart</a>
      <a class="btn btn-ghost" href="/guides/">Browse all guides</a></div>
    </div>
    <div class="hero-art">{scene("hero")}</div>
  </div>
</section>
<section class="wrap tiles">{tiles}</section>
{feat_html}
<section class="wrap">
  <div class="section-head"><h2>Latest guides</h2><a href="/guides/">See all</a></div>
  <div class="cards">{cards}</div>
</section>
{quote_cta()}
<section class="wrap promise">
  <h2>How we write these guides</h2>
  <p>Every guide is researched from veterinary, public-health and environmental sources, which we list at the bottom of the page. We never claim to have tested a product we haven't, and we'll always tell you when it's time to call a vet instead of reading a website.</p>
  <a href="/about/">More about Doody Paws</a>
</section>"""
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE_URL + "/"},
          {"@context": "https://schema.org", **org_ld()}]
    write("/", page("/", SITE, "Practical, researched guides to dog poop: the color chart, yard cleanup, disposal, "
                    "the best bags and scoopers, and what pooper scooper services cost.", main, jsonld=ld,
                    body_class="home"))


def build_guides_index(guides):
    sections = []
    for name, s, desc in CATEGORIES:
        items = [g for g in guides if g["category"] == name]
        inner = "".join(card(g) for g in items) or '<p class="muted">New guides coming soon.</p>'
        sections.append(f'<section class="cat" id="{s}"><div class="cat-head">{icon(s)}<div><h2>{name}</h2>'
                        f'<p class="muted">{esc(desc)}</p></div></div><div class="cards">{inner}</div></section>')
    main = f"""<div class="wrap page-head">{band("All guides", f"{len(guides)} guides on dog health, yard cleanup, puppies, gear and services.", "yard", "dog")}</div>
<div class="wrap">{''.join(sections)}</div>"""
    write("/guides/", page("/guides/", "All guides", "Every Doody Paws guide: dog poop health, yard cleanup, "
                           "disposal, bags, scoopers and pooper scooper services.", main))


def quote_cta(g=None):
    if not CFG.get("contact_email") or (g and g["category"] not in ("Yard", "Services")):
        return ""
    return """<section class="wrap quote-cta">
  <img class="cta-art" src="/assets/img/scene/cta.svg" alt="" width="260" height="172" loading="lazy">
  <div class="cta-text"><h2>Rather not scoop it yourself?</h2>
  <p>Tell us your ZIP code and we'll pass your request to local pooper scooper services for a free, no-obligation quote.</p></div>
  <a class="btn" href="/quote/">Find a scooper near me</a>
</section>"""


def ad_slot(name):
    """A manual AdSense unit. Empty until config has adsense_client and adsense_slots[name]."""
    client, slot = CFG.get("adsense_client"), (CFG.get("adsense_slots") or {}).get(name)
    if not client or not slot:
        return ""
    return (f'<div class="ad ad-{name}"><span class="ad-label">Advertisement</span>'
            f'<ins class="adsbygoogle" style="display:block" data-ad-client="{esc(client)}" data-ad-slot="{esc(slot)}" '
            'data-ad-format="auto" data-full-width-responsive="true"></ins>'
            '<script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></div>')


def add_in_article_ads(body):
    """Put one ad before the 3rd h2 and, on long guides, one before the 6th. Never before Sources."""
    unit = ad_slot("in_article")
    if not unit:
        return body
    parts = re.split(r'(?=<h2 id=")', body)
    out = []
    for i, part in enumerate(parts):
        if i in (3, 6) and not part.startswith('<h2 id="sources"'):
            out.append(unit)
        out.append(part)
    return "".join(out)


def toc_block(toc):
    """Contents box: open on wide screens, a tap-to-open bar on phones and tablets."""
    if len(toc) < 3:
        return ""
    items = "".join(f'<li><a href="#{i}">{esc(t)}</a></li>' for i, t in toc)
    return ('<details class="toc" open><summary>On this page</summary><ol>' + items + '</ol></details>'
            '<script>if(matchMedia("(max-width:960px)").matches)'
            'document.currentScript.previousElementSibling.open=false</script>')


def og_for(slug):
    return f"/assets/img/og/{slug}.png" if (ROOT / "static" / "img" / "og" / f"{slug}.png").exists() else "/assets/og.png"


def build_guide(g, guides, links):
    body, toc = prepare_body(g, links)
    body = add_in_article_ads(body)
    s = CAT_SLUG[g["category"]]
    related = [x for x in guides if x["category"] == g["category"] and x["slug"] != g["slug"]]
    related += [x for x in guides if x["category"] != g["category"]]
    toc_html = toc_block(toc)
    updated = "" if g["updated"] == g["date"] else f' &middot; Updated {fmt_date(g["updated"])}'
    main = f"""<article class="wrap article">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/guides/">Guides</a> / <a href="/guides/#{s}">{g['category']}</a></nav>
  <header class="article-head head-{s}">
    {head_art(g.get("art"))}<div class="head-text">
    <h1>{esc(g['title'])}</h1>
    <p class="article-meta">By the Doody Paws team &middot; {fmt_date(g['date'])}{updated} &middot; {g['reading_minutes']} min read</p></div>
  </header>
  <div class="article-grid">
    <div class="prose">{body}</div>
    <aside class="side">{toc_html}{ad_slot("sidebar")}</aside>
  </div>
</article>
{quote_cta(g)}
<div class="wrap">{ad_slot("after_article")}</div>
<section class="wrap related"><h2>Keep reading</h2><div class="cards">{''.join(card(x) for x in related[:3])}</div></section>"""
    path = f"/guides/{g['slug']}/"
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": g["title"],
           "description": g["description"], "datePublished": g["date"], "dateModified": g["updated"],
           "mainEntityOfPage": BASE_URL + path, "author": {"@type": "Organization", "name": "Doody Paws"},
           "publisher": org_ld(), "image": BASE_URL + og_for(g["slug"])},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE_URL + "/"},
              {"@type": "ListItem", "position": 2, "name": "Guides", "item": BASE_URL + "/guides/"},
              {"@type": "ListItem", "position": 3, "name": g["title"], "item": BASE_URL + path}]}]
    faq = faq_ld(body)
    if faq:
        ld.append(faq)
    write(path, page(path, g["title"], g["description"], main, og_type="article", jsonld=ld,
                      og_image=og_for(g["slug"])))


# ---------------------------------------------------------------- city pages
CITY_BASE = "/pooper-scooper-services/"


def load_cities():
    cities = []
    d = ROOT / "content" / "cities"
    if not d.exists():
        return cities
    for f in sorted(d.glob("*.html")):
        c = read_meta_file(f)
        for key in ("title", "description", "summary", "city", "state", "date"):
            if key not in c:
                sys.exit(f"cities/{f.name}: meta is missing '{key}'")
        if c.get("draft"):
            continue
        c.setdefault("updated", c["date"])
        c["category"] = "Services"
        cities.append(c)
    cities.sort(key=lambda c: c["city"])
    return cities


def city_card(c):
    return (f'<a class="card" href="{CITY_BASE}{c["slug"]}/">{card_thumb("truck", "services")}'
            f'<span class="tag tag-services">{esc(c["state"])}</span>'
            f'<h3>{esc(c["city"])}</h3><p>{esc(c["summary"])}</p></a>')


def build_city(c, cities, guides, links):
    body, toc = prepare_body(c, links)
    body = add_in_article_ads(body)
    toc_html = toc_block(toc)
    updated = "" if c["updated"] == c["date"] else f' &middot; Updated {fmt_date(c["updated"])}'
    others = [x for x in cities if x["slug"] != c["slug"]]
    cost = [g for g in guides if g["slug"] == "pooper-scooper-service-cost"]
    path = f"{CITY_BASE}{c['slug']}/"
    main = f"""<article class="wrap article">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{CITY_BASE}">Scooper services by city</a> / {esc(c['city'])}</nav>
  <header class="article-head head-services">
    {head_art("truck")}<div class="head-text">
    <h1>{esc(c['title'])}</h1>
    <p class="article-meta">By the Doody Paws team &middot; {fmt_date(c['date'])}{updated}</p></div>
  </header>
  <div class="article-grid">
    <div class="prose">{body}</div>
    <aside class="side">{toc_html}{ad_slot("sidebar")}</aside>
  </div>
</article>
{quote_cta()}
<div class="wrap">{ad_slot("after_article")}</div>
<section class="wrap related"><h2>Other cities</h2><div class="cards">{''.join(city_card(x) for x in others[:3])}{''.join(card(g) for g in cost)}</div></section>"""
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": c["title"],
           "description": c["description"], "datePublished": c["date"], "dateModified": c["updated"],
           "mainEntityOfPage": BASE_URL + path, "author": {"@type": "Organization", "name": "Doody Paws"},
           "publisher": org_ld(), "image": BASE_URL + og_for("city-" + c["slug"])},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE_URL + "/"},
              {"@type": "ListItem", "position": 2, "name": "Scooper services by city", "item": BASE_URL + CITY_BASE},
              {"@type": "ListItem", "position": 3, "name": c["city"], "item": BASE_URL + path}]}]
    write(path, page(path, c["title"], c["description"], main, og_type="article", jsonld=ld,
                      og_image=og_for("city-" + c["slug"])))


def build_city_hub(cities):
    if not cities:
        return
    main = f"""<div class="wrap page-head">{band("Pooper scooper services by city", "Local prices, the services we found in public listings, and each city's own dog-waste rules. We don't rank or endorse any company.", "services", "truck")}</div>
<div class="wrap"><div class="cards">{''.join(city_card(c) for c in cities)}</div>
<p class="muted">Don't see your city? <a href="/quote/">Request a quote</a> or read <a href="/guides/pooper-scooper-service-cost/">what pooper scooper services cost</a>.</p></div>
{quote_cta()}"""
    write(CITY_BASE, page(CITY_BASE, "Pooper scooper services by city",
                          "Pooper scooper services, local prices and dog-waste rules in major U.S. cities.", main))


PAGE_ART = {"about": (None, "yard", "lost"), "quote": ("truck", "services", "cta"), "quote-thanks": ("truck", "services", "cta"),
            "privacy": (None, "yard", None), "affiliate-disclosure": ("price-tag", "gear", None)}


def build_pages():
    subs = {
        "{{disclosure_line}}": disclosure_line(),
        "{{contact}}": (f'<a href="mailto:{esc(CFG["contact_email"])}">{esc(CFG["contact_email"])}</a>'
                        if CFG.get("contact_email") else "our contact address (coming soon)"),
        "{{today}}": fmt_date(datetime.date.today().isoformat()),
        "{{contact_email}}": esc(CFG.get("contact_email", "")),
        "{{base_url}}": BASE_URL,
    }
    for f in sorted((ROOT / "content" / "pages").glob("*.html")):
        p = read_meta_file(f)
        body = p["body"]
        for k, v in subs.items():
            body = body.replace(k, v)
        if p["slug"] == "quote" and not CFG.get("contact_email"):
            continue
        if p.get("ga_event") and CFG.get("ga4_id"):
            body += f"<script>if(window.gtag)gtag('event','{esc(p['ga_event'])}',{{form:'quote'}});</script>"
        art, tint, aside = PAGE_ART.get(p["slug"], (None, "yard", None))
        side = f'<aside class="side-art"><img src="/assets/img/scene/{aside}.svg" alt="" width="420" height="290"></aside>' if aside else ""
        main = (f'<article class="wrap article">{band(p["title"], "", tint, art)}'
                f'<div class="article-grid"><div class="prose">{body}</div>{side}</div></article>')
        write(f"/{p['slug']}/", page(f"/{p['slug']}/", p["title"], p["description"], main,
                                     noindex=bool(p.get("noindex"))))


def build_deals(links, guides):
    # /deals/ lists every pick with a live Amazon discount. Skipped entirely when there are none.
    titles = {g["slug"]: g["title"] for g in guides}
    seen, cards = set(), []
    for k, v in sorted(links.items(), key=lambda kv: -int((kv[1].get("live") or {}).get("savings_pct") or 0)):
        if not has_deal(v) or v.get("asin") in seen or v["guide"] not in titles:
            continue
        seen.add(v.get("asin"))
        cards.append(
            f'<div class="gear-item" data-ts="{esc(v["live"]["fetched"])}">{product_img(v, "gear-img")}'
            f'<p class="gear-name">{esc(v["name"])}</p>'
            f'<p class="gear-note">Featured in <a href="/guides/{v["guide"]}/">{esc(titles[v["guide"]])}</a></p>'
            f'{price_html(v)}<a class="btn btn-sm" href="{esc(link_url(v))}" rel="sponsored nofollow noopener" '
            f'target="_blank">See the deal on Amazon</a></div>')
    if not cards:
        return False
    main = (f'<article class="wrap article"><h1>Deals on products we recommend</h1><div class="prose">'
            f'<p>{disclosure_line()}</p><p>These are picks from our guides that are discounted on Amazon right now. '
            f'Prices update daily and can change at any time, so check the price on Amazon before you buy.</p>'
            f'<div class="gear">{"".join(cards)}</div></div></article>')
    write("/deals/", page("/deals/", "Deals on dog products we recommend",
                          "Today's Amazon discounts on the poop bags, scoopers, cleaners and supplements picked in our guides.",
                          main))
    return True


def build_extras(guides, cities=(), deals=False):
    today = datetime.date.today().isoformat()
    urls = [("/", today), ("/guides/", today)] + [(f"/guides/{g['slug']}/", g["updated"]) for g in guides]
    if cities:
        urls += [(CITY_BASE, today)] + [(f"{CITY_BASE}{c['slug']}/", c["updated"]) for c in cities]
    if deals:
        urls.append(("/deals/", today))
    urls += [(f"/{f.stem}/", today) for f in sorted((ROOT / "content" / "pages").glob("*.html"))
             if not read_meta_file(f).get("noindex")]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{esc(BASE_URL + u)}</loc><lastmod>{d}</lastmod></url>" for u, d in urls]
    sm.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sm), encoding="utf-8")
    if CFG.get("indexnow_key"):
        (OUT / f'{CFG["indexnow_key"]}.txt').write_text(CFG["indexnow_key"], encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")
    items = "".join(
        f"<item><title>{esc(g['title'])}</title><link>{BASE_URL}/guides/{g['slug']}/</link>"
        f"<guid>{BASE_URL}/guides/{g['slug']}/</guid><description>{esc(g['summary'])}</description>"
        f"<pubDate>{datetime.date.fromisoformat(g['date']).strftime('%a, %d %b %Y 12:00:00 +0000')}</pubDate></item>"
        for g in guides[:20])
    (OUT / "feed.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{esc(SITE)}</title>'
        f"<link>{BASE_URL}/</link><description>{esc(CFG['tagline'])}</description>{items}</channel></rss>",
        encoding="utf-8")
    main = """<div class="wrap page-head narrow"><img src="/assets/img/scene/lost.svg" alt="" width="420" height="290"><h1>That page went missing.</h1>
<p class="lede">Probably buried in the backyard. Try one of these instead:</p>
<p><a class="btn" href="/guides/">Browse all guides</a> <a class="btn btn-ghost" href="/">Go home</a></p></div>"""
    (OUT / "404.html").write_text(page("/404.html", "Page not found", "Page not found.", main, noindex=True),
                                  encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    if CFG.get("custom_domain"):
        (OUT / "CNAME").write_text(CFG["custom_domain"] + "\n", encoding="utf-8")
    if CFG.get("adsense_client"):
        pub = CFG["adsense_client"].replace("ca-", "")
        (OUT / "ads.txt").write_text(f"google.com, {pub}, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    guides = load_guides()
    n = make_og.generate([(g["slug"], g["title"], g["category"]) for g in guides]
                         + [("city-" + c["slug"], c["title"], "Services") for c in load_cities()])
    print(f"share images: {n} new or changed")
    shutil.copytree(ROOT / "static", OUT / "assets")
    shutil.copy(ROOT / "static" / "favicon.svg", OUT / "favicon.svg")
    links = load_links()
    for g in guides:
        g["art"] = pick_card_art(g, links)
    global DEALS_LIVE
    DEALS_LIVE = any(has_deal(v) for v in links.values())
    build_home(guides)
    build_guides_index(guides)
    for g in guides:
        build_guide(g, guides, links)
    cities = load_cities()
    for c in cities:
        build_city(c, cities, guides, links)
    build_city_hub(cities)
    build_pages()
    deals = build_deals(links, guides)
    build_extras(guides, cities, deals)
    stats = {"built": datetime.datetime.now().isoformat(timespec="seconds"), "base_url": BASE_URL,
             "guides": [{"slug": g["slug"], "title": g["title"], "category": g["category"], "date": g["date"],
                         "updated": g["updated"], "words": len(strip_tags(g["body"]).split()),
                         "affiliate_links": len(AFF_RE.findall(g["body"])) + len(GEAR_RE.findall(g["body"]))} for g in guides],
             "cities": [{"slug": c["slug"], "city": c["city"], "words": len(strip_tags(c["body"]).split())}
                        for c in cities]}
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "build-stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    for w in WARNINGS:
        print("WARNING:", w)
    print(f"Built {len(guides)} guides and {len(cities)} city pages into {OUT} for {BASE_URL}")


if __name__ == "__main__":
    main()
