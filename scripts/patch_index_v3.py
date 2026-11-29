#!/usr/bin/env python3
"""V3 homepage patch for Seoul Bites (idempotent).

- adds the two new guide cards and budget metadata to every guide card
- adds a "Continue where you left off" rail fed by v3.js
- loads v3.css / v3.js
- teaches the district filter which districts the new guides belong to

Run: python3 scripts/patch_index_v3.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / 'index.html'
MARK = '<!-- v3:recent -->'

# slug -> budget band (mirrors scripts/v3_data.py)
BAND = {
    'best-korean-soups-and-stews-guide': 'mid',
    'food-tour-vs-cooking-class': 'high',
    'gwangjang-market-food-guide': 'mid',
    'han-river-chimaek-picnic-guide': 'mid',
    'hongdae-late-night-food-guide': 'mid',
    'insadong-traditional-tea-and-snacks': 'mid',
    'insadong-traditional-tea-houses': 'cheap',
    'jongno-pocha-street-and-night-markets-guide': 'mid',
    'korean-bbq-meat-cuts-and-ordering-guide': 'high',
    'korean-convenience-store-food-hacks': 'cheap',
    'korean-convenience-store-snacks': 'cheap',
    'korean-fried-chicken-and-beer-guide': 'mid',
    'majang-meat-market-hanwoo-guide': 'high',
    'mangwon-market-food-guide': 'cheap',
    'mangwon-vs-gwangjang-market': 'mid',
    'myeongdong-kbbq-pork-belly-hanwoo': 'high',
    'myeongdong-korean-bbq-guide': 'mid',
    'myeongdong-street-food-guide': 'cheap',
    'seongsu-cafe-and-bakeries-guide': 'mid',
    'seoul-breakfast-food-guide': 'cheap',
    'seoul-chimaek-chicken-beer-combos': 'mid',
    'seoul-convenience-store-meal-guide': 'cheap',
    'seoul-dessert-and-sweet-treats-guide': 'cheap',
    'seoul-food-culture-and-etiquette-guide': 'cheap',
    'seoul-halal-and-vegetarian-guide': 'mid',
    'seoul-korean-barbecue-guide': 'mid',
    'seoul-korean-noodle-guide': 'cheap',
    'seoul-must-eat-dishes-index': 'mid',
    'seoul-traditional-markets-street-food-guide': 'mid',
    'seoul-vegetarian-vegan-without-fish-sauce': 'mid',
    'winter-street-food-and-desserts-guide': 'cheap',
    'seoul-street-food-prices-guide': 'cheap',
    'solo-dining-in-seoul-guide': 'mid',
}

NEW_CARDS = (
    '<article class="card" data-category="street market" data-budget="cheap">'
    '<div class="card-img-wrapper">'
    '<img class="card-img" src="https://images.unsplash.com/photo-1541696432-82c6da8ce7bf?auto=format&amp;fit=crop&amp;w=1200&amp;q=80" '
    'alt="Food stalls at a busy Korean market" loading="lazy" width="1200" height="800" decoding="async">'
    '<div class="card-overlay"><span class="badge-tag badge-street">Prices</span>'
    '<span class="badge reading-time">8 min read</span></div></div>'
    '<h3><a class="card-link" href="./seoul-street-food-prices-guide.html">'
    'Seoul Street Food Prices: What 15 Snacks Actually Cost</a></h3>'
    '<ul class="card-facts"><li><strong>Try:</strong> tteokbokki, hotteok, mandu, bindaetteok</li>'
    '<li><strong>Budget:</strong> ₩3,000–10,000 per item</li></ul>'
    '<p>Typical 2026–27 ranges, why tourist streets cost more, how to pay, and a snack-crawl builder.</p>'
    '<a href="./seoul-street-food-prices-guide.html">Read guide →</a></article>'
    '<article class="card" data-category="tradition" data-budget="mid">'
    '<div class="card-img-wrapper">'
    '<img class="card-img" src="https://images.unsplash.com/photo-1590301157890-4810ed352733?auto=format&amp;fit=crop&amp;w=1200&amp;q=80" '
    'alt="A single bowl of Korean soup with side dishes" loading="lazy" width="1200" height="800" decoding="async">'
    '<div class="card-overlay"><span class="badge-tag badge-tradition">Solo Travel</span>'
    '<span class="badge reading-time">7 min read</span></div></div>'
    '<h3><a class="card-link" href="./solo-dining-in-seoul-guide.html">'
    'Solo Dining in Seoul: Where to Eat Alone</a></h3>'
    '<ul class="card-facts"><li><strong>Best for:</strong> gukbap, kalguksu, counter BBQ</li>'
    '<li><strong>Ask:</strong> “1인분도 되나요?” (one portion?)</li></ul>'
    '<p>Eight formats that work for one person, how to order a single portion, and three sample days.</p>'
    '<a href="./solo-dining-in-seoul-guide.html">Read guide →</a></article>'
)

RECENT = (
    MARK + '<section class="v3-recent" data-v3-recent hidden aria-labelledby="v3-recent-title">'
    '<h2 class="v3-h2" id="v3-recent-title">Continue where you left off</h2>'
    '<p class="v3-note">Guides you opened recently on this device.</p></section>'
)


def main() -> None:
    html = PAGE.read_text(encoding='utf-8')

    # 1. budget metadata on existing guide cards (only inside the #guides grid)
    start = html.find('<section id="guides">')
    end = html.find('</section>', start) if start != -1 else -1
    if start != -1 and end != -1:
        grid_html = html[start:end]
        for slug, band in BAND.items():
            needle = f'href="./{slug}.html"'
            pos = grid_html.find(needle)
            if pos == -1:
                continue
            i = grid_html.rfind('<article class="card"', 0, pos)
            if i == -1:
                continue
            j = grid_html.find('>', i)
            tag = grid_html[i:j + 1]
            if 'data-budget=' in tag:
                continue
            grid_html = grid_html[:i] + tag.replace(
                '<article class="card"', f'<article class="card" data-budget="{band}"', 1) + grid_html[j + 1:]
        html = html[:start] + grid_html + html[end:]

    # 2. new cards at the top of the grid
    if 'seoul-street-food-prices-guide.html"' not in html.split('id="guides"')[1][:20000]:
        grid = '<div class="card-grid">'
        k = html.find(grid, html.find('<section id="guides"'))
        if k != -1:
            html = html[:k + len(grid)] + NEW_CARDS + html[k + len(grid):]

    # 3. recent rail before #guides
    if MARK not in html:
        anchor = '<section id="guides">'
        html = html.replace(anchor, RECENT + anchor, 1)

    # 4. assets
    if 'v3.css' not in html:
        import re
        html = re.sub(r'(<link rel="stylesheet" href="\./style\.css[^"]*">)',
                      r'\1<link rel="stylesheet" href="./v3.css">', html, count=1)
    if 'v3.js' not in html:
        html = html.replace('</body>', '<script src="./v3.js" defer></script></body>', 1)

    # 5. districts for the new guides (the homepage filter uses this map)
    old = "var sheet="
    if "'seoul-street-food-prices-guide.html':" not in html:
        key = "var saved=[];"
        # the district map lives in a compact object literal; append entries
        marker = "'hongdae-late-night-food-guide.html':'hongdae'}"
        if marker in html:
            html = html.replace(
                marker,
                "'hongdae-late-night-food-guide.html':'hongdae',"
                "'seoul-street-food-prices-guide.html':'jongno myeongdong hongdae',"
                "'solo-dining-in-seoul-guide.html':'myeongdong jongno hongdae seongsu'}", 1)

    PAGE.write_text(html, encoding='utf-8')
    print('index patched')


if __name__ == '__main__':
    main()
