#!/usr/bin/env python3
"""Rebuild rss.xml from the newest guides (idempotent).

Uses the git first-commit date of each page so the feed stays stable, and writes
well-formed XML (the previous file leaked backslashes into guid isPermaLink).

Run: python3 scripts/rebuild_rss.py
"""
from html import escape, unescape
from pathlib import Path
import re
import subprocess
from email.utils import format_datetime
from datetime import datetime, timezone, timedelta

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://jinyou1129-bit.github.io/seoul-bites-guide/'
SKIP = {'index.html', 'about.html', 'advertise.html', 'contact.html', 'privacy.html',
        'seoul-cafe-hopping-seongsu-guide.html'}
LIMIT = 12
KST = timezone(timedelta(hours=9))


def git_date(name):
    out = subprocess.run(['git', 'log', '-1', '--diff-filter=A', '--format=%cI', '--', name],
                         cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return out or datetime.now(KST).isoformat()


def main():
    rows = []
    for path in sorted(ROOT.glob('*.html')):
        if path.name in SKIP or not path.is_file():
            continue
        html = path.read_text(encoding='utf-8')
        title = re.search(r'<title>(.*?)</title>', html, re.S)
        desc = re.search(r'<meta name="description" content="([^"]*)"', html)
        if not title or not desc:
            continue
        rows.append((git_date(path.name), path.name,
                     unescape(title.group(1)).strip(), unescape(desc.group(1)).strip()))
    rows.sort(reverse=True)
    items = ''
    for stamp, name, title, desc in rows[:LIMIT]:
        try:
            dt = datetime.fromisoformat(stamp)
        except ValueError:
            dt = datetime.now(KST)
        items += (
            '    <item>\n'
            f'      <title>{escape(title)}</title>\n'
            f'      <link>{BASE}{name}</link>\n'
            f'      <description>{escape(desc)}</description>\n'
            f'      <pubDate>{format_datetime(dt)}</pubDate>\n'
            f'      <guid isPermaLink="true">{BASE}{name}</guid>\n'
            '    </item>\n')
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<rss version="2.0">\n  <channel>\n'
           '    <title>Seoul Bites Guide | Korean Food &amp; Dining for Travelers</title>\n'
           f'    <link>{BASE}</link>\n'
           '    <description>Curated food guides, restaurant ordering tips, and street eats in Seoul.</description>\n'
           '    <language>en</language>\n'
           f'{items}  </channel>\n</rss>\n')
    (ROOT / 'rss.xml').write_text(xml, encoding='utf-8')
    print(f'rss: {min(len(rows), LIMIT)} items')


if __name__ == '__main__':
    main()
