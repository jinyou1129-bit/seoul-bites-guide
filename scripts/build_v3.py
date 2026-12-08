#!/usr/bin/env python3
"""V3 layer for Seoul Bites: quick takeaways, at-a-glance facts and a saved checklist.

Idempotent: every block is wrapped in v3 markers that are removed and rebuilt on
each run, so the daily generator's new pages can be upgraded with the same script.

Run: python3 scripts/build_v3.py
"""
from pathlib import Path
from html import escape

import v3_data

ROOT = Path(__file__).resolve().parent.parent
SKIP = {
    'index.html', 'about.html', 'advertise.html', 'contact.html', 'privacy.html',
    'seoul-cafe-hopping-seongsu-guide.html',
}
START_T, END_T = '<!-- v3:takeaways:start -->', '<!-- v3:takeaways:end -->'
START_C, END_C = '<!-- v3:checklist:start -->', '<!-- v3:checklist:end -->'


def strip(page: str, start: str, end: str) -> str:
    while start in page:
        i = page.index(start)
        j = page.index(end, i) + len(end)
        page = page[:i] + page[j:]
    return page


def takeaways(slug: str, d: dict) -> str:
    lis = ''.join(f'<li>{escape(x)}</li>' for x in d['takeaways'])
    rows = ''.join(
        f'<div><dt>{k}</dt><dd>{escape(d[key])}</dd></div>'
        for k, key in (('Where', 'where'), (d.get('time_label', 'Time needed'), 'time'),
                       ('Budget', 'budget'), ('Best time', 'best'))
    )
    return (
        f'{START_T}<section class="v3-takeaways" aria-labelledby="v3-takeaways-{slug}">'
        f'<p class="v3-kicker">Quick takeaways</p>'
        f'<h2 id="v3-takeaways-{slug}" class="v3-h2">The short version</h2>'
        f'<ul class="v3-takeaway-list">{lis}</ul>'
        f'<dl class="v3-glance">{rows}</dl>'
        '<p class="v3-note">Planning estimates for travellers, not quotes — confirm prices, '
        'hours and opening days on the spot.</p>'
        f'</section>{END_T}'
    )


def checklist(slug: str, d: dict) -> str:
    lis = ''.join(
        f'<li><label><input type="checkbox" data-check="{i}"> <span>{escape(x)}</span></label></li>'
        for i, x in enumerate(d['items'], 1)
    )
    return (
        f'{START_C}<section class="v3-checklist" data-v3-checklist="{slug}" '
        f'aria-labelledby="v3-check-{slug}">'
        f'<h2 id="v3-check-{slug}" class="v3-h2">Before you go: quick checklist</h2>'
        '<p class="v3-check-intro">Tick these off as you plan. Your ticks stay in this browser only.</p>'
        f'<ul class="v3-check-list">{lis}</ul>'
        '<div class="v3-check-foot">'
        '<p class="v3-check-status" role="status" aria-live="polite">0 of '
        f'{len(d["items"])} done</p>'
        '<button type="button" class="v3-check-reset">Reset checklist</button>'
        '</div></section>'
        f'{END_C}'
    )


def insert_after_save_row(page: str, block: str) -> tuple[str, bool]:
    for marker in ('<div class="save-row">', '<div class="save-row" '):
        i = page.find(marker)
        if i != -1:
            j = page.index('</div>', page.index('</button>', i)) + len('</div>')
            return page[:j] + block + page[j:], True
    m = page.find('</h1>')
    if m != -1:
        return page[:m + 5] + block + page[m + 5:], True
    return page, False


def insert_before(page: str, anchor: str, block: str) -> tuple[str, bool]:
    i = page.find(anchor)
    if i != -1:
        return page[:i] + block + page[i:], True
    return page, False


def add_assets(page: str) -> str:
    if 'v3.css' not in page:
        css = '<link rel="stylesheet" href="./style.css">'
        page = page.replace(css, css + '<link rel="stylesheet" href="./v3.css">', 1)
    if 'v3.js' not in page:
        page = page.replace('</body>', '<script src="./v3.js" defer></script></body>', 1)
    return page


def fallback(slug: str, page: str) -> dict:
    """Values for a page the daily generator just wrote, taken from that page only.

    Nothing is invented: the bullets come from the page's own list items, and the
    at-a-glance cells are fixed honest placeholders.
    """
    import re
    body = page[page.find('<h1'):page.find('</main>')]
    first_p = re.search(r'<p[^>]*>(.*?)</p>', body, re.S)
    p_text = re.sub(r'<[^>]+>', '', first_p.group(1)).strip() if first_p else ''
    items = [re.sub(r'<[^>]+>', '', x).strip()
             for x in re.findall(r'<li[^>]*>(.*?)</li>', body, re.S)][:2]
    bullets = ([p_text] if p_text else []) + [i for i in items if i][:2]
    while len(bullets) < 3:
        bullets.append('Check current hours, prices and payment methods before you set out.')
    return {
        'takeaways': bullets[:3],
        'where': 'See the stops listed in this guide',
        'time': '1–2 h (estimate)',
        'budget': 'Check the menu or stall sign',
        'best': 'Check current opening hours',
        'band': 'mid', 'area': 'city',
        'items': [
            'Check current opening hours',
            'Bring some cash as a backup',
            'Save the Korean phrase cards on your phone',
        ],
    }


def main() -> None:
    done, missing = [], []
    for slug, d in v3_data.PAGES.items():
        path = ROOT / f'{slug}.html'
        if not path.exists():
            missing.append(slug)
            continue
        page = path.read_text(encoding='utf-8')
        page = strip(strip(page, START_T, END_T), START_C, END_C)
        page, ok_t = insert_after_save_row(page, takeaways(slug, d))
        page, ok_c = insert_before(page, '<!-- engage:start -->', checklist(slug, d))
        if not ok_c:
            page, ok_c = insert_before(page, '<section class="subscribe-box">', checklist(slug, d))
        if not ok_c:
            page, ok_c = insert_before(page, '</main>', checklist(slug, d))
        page = add_assets(page)
        path.write_text(page, encoding='utf-8')
        done.append(f'{slug} (top:{ok_t} checklist:{ok_c})')

    # Pages written later by the daily generator still get the V3 shell, with
    # summary text derived from their own body copy.
    for path in sorted(ROOT.glob('*.html')):
        if not path.is_file():
            continue
        slug = path.stem
        if path.name in SKIP or slug in v3_data.PAGES:
            continue
        page = path.read_text(encoding='utf-8')
        if '<h1' not in page or '</main>' not in page:
            continue
        d = fallback(slug, page)
        page = strip(strip(page, START_T, END_T), START_C, END_C)
        page, ok_t = insert_after_save_row(page, takeaways(slug, d))
        page, ok_c = insert_before(page, '<!-- engage:start -->', checklist(slug, d))
        if not ok_c:
            page, ok_c = insert_before(page, '</main>', checklist(slug, d))
        page = add_assets(page)
        path.write_text(page, encoding='utf-8')
        done.append(f'{slug} (auto: top:{ok_t} checklist:{ok_c})')
    print(f'upgraded {len(done)} pages')
    for line in done:
        print('  -', line)
    if missing:
        print('no page for:', ', '.join(missing))


if __name__ == '__main__':
    main()
