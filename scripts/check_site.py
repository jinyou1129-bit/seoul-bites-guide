#!/usr/bin/env python3
"""Health check for the published site. Exits 1 on anything that would break a page.

Checks
  * index.html is a complete document (doctype, head, header, one card grid, footer, </html>)
  * every card in the guides grid points to a page that exists (no 404 links)
  * every root .html page is a complete document with a <title>
  * no `<name>.html/<name>.html` folders (they turn /name.html into a 301 then 404)
  * sitemap.xml and rss.xml parse and their URLs exist
  * sitemap.xml lists every root page
  * articles.html exists and links every guide

Run: python3 scripts/check_site.py
"""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SM = 'http://www.sitemaps.org/schemas/sitemap/0.9'
# Pages that are not guides: the home page, site pages, the redirect stub and the archive.
INFRA = {'index.html', 'about.html', 'advertise.html', 'contact.html', 'privacy.html', 'articles.html'}
STUB = {'seoul-cafe-hopping-seongsu-guide.html'}
problems = []


def fail(msg):
    problems.append(msg)


def main():
    pages = sorted(p.name for p in ROOT.glob('*.html') if p.is_file())
    guides = [n for n in pages if n not in INFRA and n not in STUB]

    # stray nested folders
    for p in ROOT.iterdir():
        if p.is_dir() and p.name.endswith('.html') and not p.name.startswith('.'):
            fail(f'nested page folder: {p.name}/')

    # index.html
    index = (ROOT / 'index.html').read_text(encoding='utf-8')
    if not index.lstrip()[:15].lower().startswith('<!doctype'):
        fail('index.html does not start with <!doctype')
    for needle, label in (('</head>', 'head'), ('<header', 'header'), ('<footer', 'footer'), ('</html>', 'closing html')):
        if needle not in index:
            fail(f'index.html lost its {label}')
    grids = re.findall(r'<div[^>]*class="[^"]*\bcard-grid\b[^"]*"[^>]*>', index, re.I)
    if len(grids) != 1:
        fail(f'index.html has {len(grids)} card grids (expected 1)')
    if '<section id="guides">' not in index:
        fail('index.html has no <section id="guides">')
    cards = re.findall(r'class="card-link" href="(?:\./)?([^"]+\.html)"', index)
    if len(cards) < 100:
        fail(f'index.html lists only {len(cards)} guides')
    seen = set()
    for name in cards:
        if name in seen:
            fail(f'index.html links {name} twice')
        seen.add(name)
        if not (ROOT / name).is_file():
            fail(f'index.html card points to a missing page: {name}')

    # every page is a document
    for name in pages:
        html = (ROOT / name).read_text(encoding='utf-8', errors='ignore')
        if name not in STUB:
            if not html.lstrip()[:15].lower().startswith('<!doctype'):
                fail(f'{name}: no <!doctype')
            if '<title>' not in html:
                fail(f'{name}: no <title>')
            if '</html>' not in html:
                fail(f'{name}: no closing </html>')
        for target in re.findall(r'href="(?:\./)?([a-zA-Z0-9\-]+\.html)(?:[#?][^"]*)?"', html):
            if target not in {p.name for p in ROOT.glob('*.html')} and target not in INFRA | STUB:
                fail(f'{name}: link to missing page {target}')

    # sitemap
    try:
        root = ET.parse(ROOT / 'sitemap.xml').getroot()
        locs = [e.text or '' for e in root.findall(f'.//{{{SM}}}loc')]
        if root.tag != f'{{{SM}}}urlset':
            fail('sitemap.xml root is not urlset')
        listed = {u.rsplit('/', 1)[-1] for u in locs}
        for u in locs:
            tail = u.rsplit('/', 1)[-1]
            if tail and tail.endswith('.html') and not (ROOT / tail).is_file():
                fail(f'sitemap.xml lists a missing page: {u}')
        for name in pages:
            if name in STUB:
                continue
            if name == 'index.html':
                if not any(u.rstrip('/').endswith('seoul-bites-guide') for u in locs):
                    fail('sitemap.xml has no site root url')
                continue
            if name not in listed:
                fail(f'sitemap.xml is missing {name}')
    except ET.ParseError as exc:
        fail(f'sitemap.xml does not parse: {exc}')

    # rss
    try:
        root = ET.parse(ROOT / 'rss.xml').getroot()
        items = root.findall('.//item')
        if not items:
            fail('rss.xml has no items')
        for link in (i.findtext('link') or '' for i in items):
            tail = link.rsplit('/', 1)[-1]
            if tail and tail.endswith('.html') and not (ROOT / tail).is_file():
                fail(f'rss.xml links a missing page: {link}')
    except ET.ParseError as exc:
        fail(f'rss.xml does not parse: {exc}')

    # archive
    archive = ROOT / 'articles.html'
    if not archive.is_file():
        fail('articles.html is missing')
    else:
        listed = set(re.findall(r'href="(?:\./)?([a-zA-Z0-9\-]+\.html)"', archive.read_text(encoding='utf-8')))
        missing = [g for g in guides if g not in listed]
        if missing:
            fail(f'articles.html is missing {len(missing)} guides, e.g. {missing[:3]}')

    if problems:
        print(f'{len(problems)} problem(s):')
        for p in problems:
            print('  -', p)
        return 1
    print(f'OK: {len(pages)} pages, {len(cards)} home cards, sitemap and rss valid')
    return 0


if __name__ == '__main__':
    sys.exit(main())
