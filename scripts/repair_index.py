#!/usr/bin/env python3
"""Rebuild Seoul Bites Guide index.html from the last intact document and add a full archive page.

Why: between 2026-12-11 and 2026-12-14 the homepage lost its <!doctype>/<head>/<header>
skeleton and became a bare card fragment, so the site rendered as raw markup and
scripts/generate_post.py could no longer find <section id="guides"><div class="card-grid">.

This script:
  1. starts from a known-good document (the commit given on the command line, or
     scripts/index_base.html when the checkout has no history),,
  2. keeps every card whose target page exists, dropping duplicates and dead links,
  3. prepends cards for guides published after that document was written,
  4. writes articles.html listing every published guide,
so both files can be rebuilt at any time. generate_post.py calls rebuild() itself when
index.html has been overwritten by the external publisher as a truncated fragment.

Run: python3 scripts/repair_index.py [<good-commit>]
"""
from html import escape, unescape
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://jinyou1129-bit.github.io/seoul-bites-guide/'
BASE_COMMIT = sys.argv[1] if len(sys.argv) > 1 else None
# Stored copy of the last intact homepage. The Actions runner checks out with depth 1,
# so `git show <old commit>:index.html` is not available there; this file is.
BASE_FILE = ROOT / 'scripts' / 'index_base.html'
INFRA = {'index.html', 'about.html', 'advertise.html', 'contact.html', 'privacy.html', 'articles.html'}
STUBS = {'seoul-cafe-hopping-seongsu-guide.html'}
IMAGES = {
    'street': 'https://images.unsplash.com/photo-1538485399081-7191377e8241?auto=format&amp;fit=crop&amp;w=1200&amp;q=80',
    'market': 'https://images.unsplash.com/photo-1553163147-622ab57be1c7?auto=format&amp;fit=crop&w=1200&q=80',
    'tradition': 'https://images.unsplash.com/photo-1590301157890-4810ed352733?auto=format&amp;fit=crop&w=1200&q=80',
    'kbbq': 'https://images.unsplash.com/photo-1546833999-b9f581a1996d?auto=format&amp;fit=crop&w=1200&q=80',
    'cafe': 'https://images.unsplash.com/photo-1554118811-1e0d58224f24?auto=format&fit=crop&w=1200&q=80',
}
BADGE = {'street': 'Street Food', 'market': 'Markets', 'tradition': 'Traditional Food',
         'kbbq': 'K-BBQ', 'cafe': 'Cafe & Sweets'}
KEYWORDS = (
    ('kbbq', ('bbq', 'hanwoo', 'samgyeopsal', 'galbi', 'gopchang', 'majang')),
    ('cafe', ('cafe', 'bakery', 'dessert', 'bingsu', 'tea-', 'tea-house', 'coffee', 'hangwa', 'yakgwa',
              'hotteok', 'bungeoppang', 'patjuk', 'sweet', 'desserts', 'bread')),
    ('market', ('market', 'gwangjang', 'mangwon', 'tongin', 'namdaemun', 'noryangjin', 'jungbu',
                'gyeongdong', 'seoullo')),
    ('street', ('street', 'bunsik', 'tteokbokki', 'twigim', 'kkochi', 'toast', 'eomuk', 'convenience',
                'picnic', 'takeout', 'snack', 'corn-dog', 'dosirak', 'jjimjilbang', 'pojangmacha')),
)


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True).stdout


def published(name):
    out = git('log', '-1', '--diff-filter=A', '--format=%cs', '--', name).strip()
    return out or '2026-12-14'


def meta(name):
    html = (ROOT / name).read_text(encoding='utf-8', errors='ignore')
    title = re.search(r'<title>(.*?)</title>', html, re.S)
    desc = re.search(r'<meta name="description" content="([^"]*)"', html)
    title = unescape(re.sub(r'\s*[|—–-]\s*Seoul Bites Guide\s*$', '', title.group(1))).strip() if title else name[:-5]
    desc = unescape(desc.group(1)).strip() if desc else f'A Seoul food guide for travelers: {title}.'
    words = len(re.sub(r'<[^>]+>', ' ', html).split())
    read = max(5, min(12, round(words / 210))) if words else 6
    return title, desc, read


def category(name):
    low = name.lower()
    for cat, keys in KEYWORDS:
        if any(k in low for k in keys):
            return cat
    return 'tradition'


def make_card(name, newest=False):
    title, desc, read = meta(name)
    cat = category(name)
    short = desc if len(desc) <= 135 else desc[:132].rsplit(' ', 1)[0] + '…'
    tag = 'New Guide · ' if newest else ''
    return ('<article class="card" data-category="' + cat + '">'
            '<div class="card-img-wrapper"><img class="card-img" src="' + IMAGES[cat] + '" alt="'
            + escape(title, quote=True) + '" loading="lazy" width="1200" height="800" decoding="async">'
            '<div class="card-overlay"><span class="badge-tag badge-' + cat + '">' + tag + BADGE[cat] + '</span>'
            '<span class="badge reading-time">' + str(read) + ' min read</span></div></div>'
            '<h3><a class="card-link" href="./' + name + '">' + escape(title) + '</a></h3>'
            '<p>' + escape(short) + '</p>'
            '<a href="./' + name + '">Read guide &rarr;</a></article>')


def guide_pages():
    return sorted(p.name for p in ROOT.glob('*.html')
                  if p.is_file() and p.name not in INFRA and p.name not in STUBS
                  and 'noindex' not in p.read_text(encoding='utf-8', errors='ignore')[:2000])


def base_document(commit=None):
    """A complete homepage to rebuild from: the given commit if history has it, else the stored copy."""
    if commit:
        text = git('show', f'{commit}:index.html')
        if text.lstrip()[:15].lower().startswith('<!doctype'):
            return text
    if BASE_FILE.is_file():
        text = BASE_FILE.read_text(encoding='utf-8')
        if text.lstrip()[:15].lower().startswith('<!doctype'):
            return text
    raise SystemExit('no usable base homepage: neither git history nor scripts/index_base.html')


def rebuild(commit=None):
    """Return the repaired homepage document without writing it."""
    pages = guide_pages()
    base = base_document(commit)
    if not base.lstrip().lower().startswith('<!doctype'):
        raise SystemExit(f'{commit}:index.html is not a full document; pick another commit')
    start = base.find('<section id="guides">')
    end = base.find('</section>', start)
    grid_open = base.find('<div class="card-grid">', start)
    if min(start, end, grid_open) == -1:
        raise SystemExit('no guides grid in the base document')
    grid = base[grid_open + len('<div class="card-grid">'):end]

    kept, seen = [], set()
    for card in re.findall(r'<article class="card".*?</article>', grid, re.S):
        m = re.search(r'class="card-link" href="(?:\./)?([^"]+\.html)"', card)
        if not m:
            continue
        name = m.group(1)
        if name in seen or not (ROOT / name).is_file() or name in INFRA:
            continue
        seen.add(name)
        kept.append(card)

    added = [n for n in pages if n not in seen]
    added.sort(key=lambda n: (published(n), n), reverse=True)
    new_cards = [make_card(n, newest=published(n) >= '2026-12-11') for n in added]

    body = (base[:grid_open + len('<div class="card-grid">')]
            + '\n' + '\n'.join(new_cards) + '\n' + '\n'.join(kept) + '\n        '
            + base[end:])
    # navigation: offer the full archive next to the other sections
    if 'articles.html' not in body:
        body = body.replace('<nav><a href="./seoul-must-eat-dishes-index.html">',
                            '<nav><a href="./articles.html">All guides</a>'
                            '<a href="./seoul-must-eat-dishes-index.html">', 1)
    print(f'index.html: {len(new_cards)} new cards + {len(kept)} existing = {len(new_cards) + len(kept)}')
    return body


def main():
    (ROOT / 'index.html').write_text(rebuild(BASE_COMMIT), encoding='utf-8')
    print(f'articles.html: {write_archive()} guides')


def write_archive():
    """Write articles.html: every published guide, newest first."""
    pages = guide_pages()
    rows = []
    for name in sorted(pages, key=lambda n: (published(n), n), reverse=True):
        title, desc, _read = meta(name)
        rows.append(f'<li><a href="./{name}">{escape(title)}</a>'
                    f'<span class="archive-date"> · {published(name)}</span>'
                    f'<p>{escape(desc)}</p></li>')
    archive = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>All Seoul Food Guides | Seoul Bites Guide</title>
<meta name="description" content="Every Seoul Bites Guide in one place: street food, Korean BBQ, markets, cafes, soups, snacks and a Korean phrasebook for travelers.">
<link rel="canonical" href="{BASE}articles.html">
<link rel="stylesheet" href="./style.css">
<link rel="alternate" type="application/rss+xml" title="Seoul Bites Guide RSS Feed" href="{BASE}rss.xml">
<meta property="og:type" content="website">
<meta property="og:title" content="All Seoul Food Guides | Seoul Bites Guide">
<meta property="og:description" content="Every Seoul Bites Guide in one place: street food, Korean BBQ, markets, cafes, soups, snacks and a Korean phrasebook for travelers.">
<meta property="og:url" content="{BASE}articles.html">
</head>
<body id="top">
<div class="top-bar">Brands: reach travelers planning Korea trips &mdash; <a href="./advertise.html">Advertise here</a></div>
<header><div class="logo"><a href="./index.html">Seoul Bites Guide</a></div>
<nav><a href="./articles.html">All guides</a><a href="./seoul-must-eat-dishes-index.html">Food Index</a><a href="./index.html#guides">Guides</a><a href="./about.html">About</a><a href="./advertise.html">Advertise</a><a href="./contact.html">Contact</a></nav></header>
<main class="container">
<h1 style="font-size:2.1rem;margin-bottom:12px">All Seoul food guides</h1>
<p style="color:var(--text-muted);margin-bottom:22px">Every published guide, newest first ({len(rows)} in total).</p>
<style>
.archive-list{{list-style:none;padding:0;margin:0 0 26px}}
.archive-list li{{padding:12px 0;border-bottom:1px solid #eee}}
.archive-list li a{{font-weight:700}}
.archive-date{{color:var(--text-muted);font-size:.9rem}}
.archive-list li p{{margin:6px 0 0;color:var(--text-muted);font-size:.95rem}}
</style>
<ul class="archive-list">
{chr(10).join(rows)}
</ul>
<p><a href="./index.html#guides">Back to the homepage guides &rarr;</a></p>
</main>
<footer><div><a href="./privacy.html">Privacy Policy</a> &bull; <a href="./about.html">About</a> &bull; <a href="./advertise.html">Advertise</a> &bull; <a href="./contact.html">Contact</a></div>
<div class="disclaimer">Prices and availability change. This is general travel information.</div>
<div>&copy; 2026 Seoul Bites Guide.</div></footer>
<script src="./engage.js" defer></script>
</body>
</html>
'''
    (ROOT / 'articles.html').write_text(archive, encoding='utf-8')
    return len(rows)


if __name__ == '__main__':
    main()
