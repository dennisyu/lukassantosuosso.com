#!/usr/bin/env python3
"""Check a one-page GitHub Pages site. Local files by default, --live for the published site. Standard library only.

The site address comes from the CNAME file, so this file works unchanged in another repo.
"""
import json, re, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOMAIN = (ROOT / "CNAME").read_text().strip()
BASE = f"https://{DOMAIN}/"
_page_files = ["index.html", "isabella/index.html"] + sorted(
    str(p.relative_to(ROOT)) for p in (ROOT / "posts").glob("*/index.html")
) if (ROOT / "posts").is_dir() else ["index.html", "isabella/index.html"]
PAGES = {n: n[: -len("index.html")] for n in _page_files if (ROOT / n).is_file()}
LIVE = "--live" in sys.argv
# Wording that must not change until Dennis says so.
HELD = {
    "lukassantosuosso.com": {"index.html": "look for my brother Nick's name in PayPal", "isabella/index.html": "Look for his name in PayPal before sending."},
    "nicksantosuosso.com": {"index.html": "Look for my name, Nick, in PayPal.", "isabella/index.html": "Look for my name in PayPal before sending."},
}.get(DOMAIN, {})
bad = []


def fetch(url, method="GET"):
    req = urllib.request.Request(url, method=method, headers={"User-Agent": "Mozilla/5.0 (site check)"})
    for attempt in range(4):  # a network drop on this computer is not a broken page, so try again
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.status, r.read() if method == "GET" else b""
        except urllib.error.HTTPError as e:
            return e.code, b""
        except Exception as e:  # noqa: BLE001 - report any network failure that lasts
            error = type(e).__name__
            time.sleep(1 + attempt)
    return error, b""


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.refs, self.links, self.noalt, self.nosize, self.h1 = [], set(), set(), [], [], 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        self.h1 += tag == "h1"
        if tag == "img":
            self.refs.add(a.get("src", ""))
            if "alt" not in a:
                self.noalt.append(a.get("src"))
            if not (a.get("width") and a.get("height")):
                self.nosize.append(a.get("src"))
        if tag in ("source", "track", "video") and a.get("src"):
            self.refs.add(a["src"].split("#")[0])
        if tag == "meta" and a.get("property", a.get("name")) in ("og:image", "twitter:image"):
            self.refs.add(a["content"])
            if not a["content"].startswith("https://"):
                bad.append(f"share picture is not a full address: {a['content']}")
        if tag == "a" and a.get("href"):
            self.links.add(a["href"])


external = set()
for name, path in PAGES.items():
    html = fetch(BASE + path)[1].decode() if LIVE else (ROOT / name).read_text()
    p = Page()
    p.feed(html)
    refs = p.refs | set(re.findall(r'url\("?([^")]+\.(?:jpg|webp|png|woff2))"?\)', html))
    files = set()
    temporary = {r for r in refs if "googleusercontent.com" in r}
    if temporary:
        bad.append(f"{name}: {len(temporary)} pictures use temporary Google addresses, which expire")
    for ref in refs | p.links:
        if ref.startswith(("mailto:", "tel:", "data:")):
            continue
        full = urllib.parse.urljoin(BASE + path, ref)
        url, frag = urllib.parse.urldefrag(full)
        if url == BASE + path and frag and frag not in p.ids:
            bad.append(f"{name}: #{frag} goes nowhere")
        if url.startswith(BASE):
            files.add(url)
        elif ref in p.links and "paypal" not in url:
            external.add(url)
    if LIVE:
        with ThreadPoolExecutor(6) as ex:
            for url, (code, _) in zip(files, ex.map(lambda u: fetch(u, "HEAD"), files)):
                if code != 200:
                    bad.append(f"{name}: {url} -> {code}")
    else:
        for url in files:
            f = ROOT / urllib.parse.unquote(url[len(BASE):])
            if not (f.is_file() or (f / "index.html").is_file()):
                bad.append(f"{name}: missing file {url}")
    if len(p.ids) != len(set(p.ids)):
        bad.append(f"{name}: duplicate ids")
    if p.h1 != 1:
        bad.append(f"{name}: {p.h1} main headings, expected 1")
    bad += [f"{name}: no alt text on {s}" for s in p.noalt] + [f"{name}: no size on {s}" for s in p.nosize if s not in temporary]
    if name in HELD and HELD[name] not in html.replace("&#39;", "'"):
        bad.append(f"{name}: the held PayPal wording changed")
    for block in re.findall(r'<script type="application/ld\+json">([\s\S]*?)</script>', html):
        json.loads(block)
    if name == "index.html":
        posts, cards = len(re.findall(r"<article\b", html)), html.count('class="feed-card"')
        said = [int(n) for pair in re.findall(r"<b>(\d+)</b>\s*<span>Posts|(\d+) posts ·", html) for n in pair if n]
        if {posts, cards, *said} != {posts}:
            bad.append(f"post count does not match: {posts} posts, {cards} cards, the page says {said}")
    print(f"{name}: {len(files)} files and pages, {len(p.links)} links")

with ThreadPoolExecutor(8) as ex:
    for url, (code, _) in zip(external, ex.map(fetch, external)):
        if code != 200:
            bad.append(f"outside link {url} -> {code}")
print(f"{len(external)} outside links")
print("\n".join(["FAIL"] + bad) if bad else "PASS")
sys.exit(bool(bad))
