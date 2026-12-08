#!/usr/bin/env python3
"""Build the Arabic pages (ar/index.html, ar/apps.html) from the English originals.

Every visible string on both pages lives in that page's translation dictionary and
is marked with data-i18n. This script writes the Arabic version of each page by
swapping those strings for their Arabic values, setting lang/dir, an Arabic
title/description/canonical, and rewriting relative paths for the /ar/ folder.

Run it from the repo root after any edit to index.html or apps.html:

    python tools/build-ar.py

Nothing else in the repo needs to change: sitemap.xml and the hreflang links in
both language versions already point at these files.
"""
import json
import os
import re
import sys

BASE = "https://abanoubwalid6-create.github.io/Themes/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAGES = [
    {
        "src": "index.html",
        "out": "ar/index.html",
        "en_url": BASE,
        "ar_url": BASE + "ar/",
        "title_ar": "شاومي ستوديو · ثيمات وخلفيات وقنوات شاومي",
        "desc_ar": "منصة مستقلة لمحبي شاومي وHyperOS: ثيمات وخلفيات 4K وتطبيقات وتحديثات، وكل قنوات شاومي ستوديو في مكان واحد.",
    },
    {
        "src": "apps.html",
        "out": "ar/apps.html",
        "en_url": BASE + "apps.html",
        "ar_url": BASE + "ar/apps.html",
        "title_ar": "مكتبة تطبيقات شاومي وHyperOS · شاومي ستوديو",
        "desc_ar": "تطبيقات وتعديلات من قنوات شاومي ستوديو: HyperiOS وGboard Blur وغيرها، وكل واحد بلينك مباشر لمنشور تيليجرام.",
    },
]

PAIR = re.compile(r"([A-Za-z0-9_]+)\s*:\s*'((?:[^'\\]|\\.)*)'")
UNESCAPE = {"\\'": "'", "\\\\": "\\"}


def read_dicts(html, page):
    """Pull the en/ar translation objects out of the page's inline script."""
    start = html.find("const translations")
    if start < 0:
        start = html.find("const T = {")
    if start < 0:
        sys.exit("%s: could not find the translation dictionary" % page)
    end = html.find("\n  };", start)
    if end < 0:
        sys.exit("%s: could not find the end of the translation dictionary" % page)
    block = html[start:end]

    en_at = re.search(r"\ben\s*:\s*\{", block)
    ar_at = re.search(r"\bar\s*:\s*\{", block)
    if not en_at or not ar_at or ar_at.start() < en_at.start():
        sys.exit("%s: unexpected translation dictionary layout" % page)

    def pairs(text):
        out = {}
        for key, value in PAIR.findall(text):
            for bad, good in UNESCAPE.items():
                value = value.replace(bad, good)
            out[key] = value
        return out

    en = pairs(block[en_at.end():ar_at.start()])
    ar = pairs(block[ar_at.end():])
    if not en or not ar:
        sys.exit("%s: empty translation dictionary" % page)
    return en, ar


def swap_text(html, ar):
    """Replace the text of every data-i18n element with its Arabic string."""
    pattern = re.compile(r'(<(\w+)([^>]*\bdata-i18n="([^"]+)"[^>]*)>)(.*?)(</\2>)', re.S)
    missing = []

    def repl(m):
        key = m.group(4)
        if key not in ar:
            missing.append(key)
            return m.group(0)
        return m.group(1) + ar[key] + m.group(6)

    out = pattern.sub(repl, html)
    if missing:
        sys.exit("missing Arabic strings for: " + ", ".join(sorted(set(missing))))
    return out


def fix_relative(html):
    """Point relative hrefs/srcs one level up, for living inside /ar/."""
    def repl(m):
        attr, value = m.group(1), m.group(2)
        if re.match(r"(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//|#)", value):
            return m.group(0)
        return '%s="../%s"' % (attr, value)

    return re.sub(r'\b(href|src)="([^"]+)"', repl, html)


def set_head(html, page):
    def one(pattern, replacement, flags=0):
        nonlocal html
        new, n = re.subn(pattern, replacement, html, count=1, flags=flags)
        if n != 1:
            sys.exit("%s: could not set %s" % (page["src"], pattern))
        html = new

    title = page["title_ar"]
    desc = page["desc_ar"]
    url = page["ar_url"]

    one(r"<title>.*?</title>", "<title>%s</title>" % title, re.S)
    one(r'<meta name="description" content="[^"]*">',
        '<meta name="description" content="%s">' % desc)
    one(r'<meta property="og:title" content="[^"]*">',
        '<meta property="og:title" content="%s">' % title)
    one(r'<meta property="og:description" content="[^"]*">',
        '<meta property="og:description" content="%s">' % desc)
    one(r'<meta name="twitter:title" content="[^"]*">',
        '<meta name="twitter:title" content="%s">' % title)
    one(r'<meta name="twitter:description" content="[^"]*">',
        '<meta name="twitter:description" content="%s">' % desc)
    one(r'<meta property="og:image:alt" content="[^"]*">',
        '<meta property="og:image:alt" content="%s">' % title)
    one(r'<meta name="twitter:image:alt" content="[^"]*">',
        '<meta name="twitter:image:alt" content="%s">' % title)
    one(r'<link rel="canonical" href="[^"]*">',
        '<link rel="canonical" href="%s">' % url)
    one(r'<meta property="og:url" content="[^"]*">',
        '<meta property="og:url" content="%s">' % url)
    one(r'<meta property="og:locale" content="en_US">',
        '<meta property="og:locale" content="ar_EG">')
    one(r'<meta property="og:locale:alternate" content="ar_EG">',
        '<meta property="og:locale:alternate" content="en_US">')
    one(r'<html lang="en" dir="ltr">', '<html lang="ar" dir="rtl">')
    return html


def set_jsonld(html, page):
    """Point the structured data at the Arabic URL and list Arabic first."""
    def repl(m):
        body = m.group(1)
        body = body.replace(page["en_url"], page["ar_url"])
        body = body.replace('"inLanguage":["en","ar"]', '"inLanguage":["ar","en"]')
        try:
            json.loads(body)
        except ValueError as exc:
            sys.exit("%s: generated JSON-LD is not valid JSON: %s" % (page["src"], exc))
        return '<script type="application/ld+json">%s</script>' % body

    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', repl, html, flags=re.S)


def build(page):
    path = os.path.join(ROOT, page["src"])
    html = open(path, encoding="utf-8").read()
    en, ar = read_dicts(html, page["src"])
    html = swap_text(html, ar)
    html = set_head(html, page)
    html = set_jsonld(html, page)
    html = fix_relative(html)
    html = html.replace("navigator.serviceWorker.register('sw.js')",
                        "navigator.serviceWorker.register('../sw.js')")
    # A visitor who lands on the Arabic page without a saved choice gets Arabic.
    html = html.replace("storage.get('xiaomi-lang','en')", "storage.get('xiaomi-lang','ar')")
    html = html.replace("storage.get(xiaomi-lang-key,'en')", "storage.get(xiaomi-lang-key,'ar')")

    out = os.path.join(ROOT, page["out"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(html)
    print("wrote %s (%d bytes, %d strings)" % (page["out"], len(html), len(ar)))


for page in PAGES:
    build(page)
