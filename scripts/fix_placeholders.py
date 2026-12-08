#!/usr/bin/env python3
"""Replace leftover "coming soon" placeholders with real partner buttons (idempotent).

The daily generator used to write placeholder buttons and a disclosure that told
readers the links do not work. V3 swaps them for the same affiliate buttons the
hand-written guides use, so no page advertises a dead end.

Run: python3 scripts/fix_placeholders.py
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent

BUTTONS = (
    '<p>Booking links below are affiliate links. Prices and availability are set by each provider.</p>'
    '<div><a class="btn" href="https://www.viator.com/Seoul/d973-ttd" rel="sponsored nofollow noopener" '
    'target="_blank">Browse Seoul food tours on Viator</a>'
    '<a class="btn" href="https://www.getyourguide.com/seoul-l197/food-drinks-tc103/" '
    'rel="sponsored nofollow noopener" target="_blank">Seoul food tours on GetYourGuide</a>'
    '<a class="btn" href="https://www.airalo.com/south-korea-esim" rel="sponsored nofollow noopener" '
    'target="_blank">Airalo eSIM for Korea</a>'
    '<a class="btn" href="https://www.sayweee.com/" rel="sponsored nofollow noopener" '
    'target="_blank">Korean snacks on Weee!</a></div>'
)


def main() -> None:
    changed = 0
    for path in sorted(ROOT.glob('*.html')):
        if not path.is_file():
            continue
        html = path.read_text(encoding='utf-8')
        original = html

        # 1. the placeholder button row + "not active booking links" sentence
        html = re.sub(
            r'<h2>Optional experiences</h2>\s*<p>[^<]*placeholder[^<]*</p>\s*'
            r'<div>(?:(?!</div>).)*</div>',
            '<h2>Book a Seoul food experience</h2>' + BUTTONS,
            html, flags=re.S)

        # 2. disclosure text promising non-working buttons
        html = re.sub(
            r'The buttons below are placeholders and do not yet lead to offers\.',
            'Some links below are affiliate links; they cost you nothing extra.', html)
        html = re.sub(
            r'These buttons are placeholders, not active booking links\.',
            'Some links below are affiliate links; they cost you nothing extra.', html)

        # 3. never leave href="#" buttons behind
        html = html.replace('<a class="btn" href="#" rel="sponsored nofollow">', '<a class="btn" href="./index.html#guides">')

        # 4. pocha guide: hand-written "coming soon" cards
        html = html.replace(
            '<p>Tour booking links are coming soon. These are placeholders, not active affiliate offers. '
            'If future links are affiliated, we may earn a commission at no extra cost to you.</p>',
            '<p>Booking links below are affiliate links; prices and availability are set by each provider.</p>')
        for url, label in (
                ('https://www.viator.com/Seoul/d973-ttd', 'Compare Seoul night tours on Viator'),
                ('https://www.getyourguide.com/seoul-l197/food-drinks-tc103/', 'See market food walks on GetYourGuide')):
            html = html.replace(
                '<span>Affiliate tour link coming soon</span>',
                f'<a class="btn" href="{url}" rel="sponsored nofollow noopener" target="_blank">{label}</a>', 1)

        if html != original:
            path.write_text(html, encoding='utf-8')
            changed += 1
    print(f'placeholders fixed on {changed} pages')


if __name__ == '__main__':
    main()
