#!/usr/bin/env python3
"""Build the two V3 guide pages for Seoul Bites from the site's own shell.

The head/nav/footer/script blocks are lifted from an existing guide so the new
pages keep identical assets, language switcher and phrase dialog.

Run: python3 scripts/build_v3_pages.py
Then: add_engage -> add_seo_meta -> add_structured_data -> add_related_links -> build_v3
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / 'gwangjang-market-food-guide.html'
BASE = 'https://jinyou1129-bit.github.io/seoul-bites-guide/'

HEAD = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>{title}</title>'
        '<meta name="description" content="{desc}">'
        '<link rel="stylesheet" href="./style.css">'
        '<link rel="alternate" type="application/rss+xml" title="Seoul Bites Guide RSS" '
        f'href="{BASE}rss.xml">\n</head><body>')

SUBSCRIBE = ('<section class="subscribe-box"><h2>Get Seoul food tips</h2>'
             '<p>Subscribe for food guides and travel tips.</p>'
             '<form class="subscribe-form" action="https://formsubmit.co/6e050f7a56168f151155544eb83bea9a" method="POST">'
             '<input type="hidden" name="_subject" value="Newsletter signup from Seoul Bites Guide">'
             '<input type="hidden" name="_captcha" value="false">'
             '<input type="hidden" name="_next" value="{BASE}{slug}.html?subscribed=1">'
             '<input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off">'
             '<label for="sub-email">Email address</label>'
             '<input id="sub-email" type="email" name="email" required>'
             '<button class="btn" type="submit">Subscribe</button></form>'
             '<p class="form-note" id="sub-status" role="status" hidden style="display:none">'
             '<strong>Thanks! Your signup was sent.</strong> Look for Seoul food guides in your inbox.</p></section>')


def shell_parts():
    ref = REF.read_text(encoding='utf-8')
    top = re.search(r'<div class="top-bar">.*?</header>', ref, re.S).group(0)
    tail = ref[ref.find('<section id="guide-phrasebook"'):]
    # keep the phrasebook, then footer and scripts; drop generated blocks
    tail = re.sub(r'<!-- seo:related -->.*?</nav>\s*', '', tail, flags=re.S)
    tail = re.sub(r'<!-- engage:start -->.*?<!-- engage:end -->', '', tail, flags=re.S)
    tail = re.sub(r'<!-- v3:checklist:start -->.*?<!-- v3:checklist:end -->', '', tail, flags=re.S)
    tail = re.sub(r'<section class="ad-slot">.*?</section>', '', tail, flags=re.S)
    return top, tail


def page(title, desc, slug, body):
    top, tail = shell_parts()
    html = HEAD.format(title=title, desc=desc) + top + '<main class="container">' + body
    html += SUBSCRIBE.format(BASE=BASE, slug=slug) + tail
    return html


PRICE_ROWS = [
    ('Tteokbokki (떡볶이)', '₩4,000–6,000', 'market cup or plate', 'Gwangjang, Mangwon, street carts'),
    ('Eomuk / odeng (어묵)', '₩1,500–3,000', 'per skewer', 'street carts, market stalls'),
    ('Hotteok (호떡)', '₩1,500–3,000', 'one pancake', 'Myeongdong, Namdaemun, Insadong'),
    ('Bungeoppang (붕어빵)', '₩1,000–2,000', 'each (often 5 for ₩5,000)', 'winter carts, markets'),
    ('Dakkochi (닭꼬치)', '₩3,000–5,000', 'one skewer', 'Myeongdong, Hongdae'),
    ('Tornado potato', '₩4,000–6,000', 'one skewer', 'Myeongdong, tourist streets'),
    ('Egg bread (계란빵)', '₩2,000–3,500', 'one', 'Myeongdong, Hongdae'),
    ('Mayak gimbap (마약김밥)', '₩3,000–5,000', 'small set', 'Gwangjang Market'),
    ('Gimbap roll (김밥)', '₩3,500–5,000', 'one roll', 'bunsik shops, markets'),
    ('Mandu (만두)', '₩4,000–7,000', 'steamed portion (5–6)', 'markets, bunsik, stalls'),
    ('Bindaetteok (빈대떡)', '₩5,000–8,000', 'one pancake', 'Gwangjang Market'),
    ('Twigim (튀김)', '₩1,000–2,000', 'per piece', 'bunsik shops, market stalls'),
    ('Sundae (순대)', '₩4,000–6,000', 'small portion', 'markets, bunsik'),
    ('Corn dog', '₩2,500–5,000', 'one', 'Myeongdong, Hongdae, marts'),
    ('Cup ramyeon (컵라면)', '₩1,500–2,500', 'one cup', 'convenience stores'),
]


def price_table():
    rows = ''.join(
        f'<tr><td><strong>{n}</strong></td><td>{p}</td><td>{u}</td><td>{w}</td></tr>'
        for n, p, u, w in PRICE_ROWS)
    return ('<div class="table-box"><table><caption>Indicative 2026–27 street-food prices in Seoul</caption>'
            '<thead><tr><th>Item</th><th>Typical range</th><th>Unit</th><th>Where you see it</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


BUILDER_ITEMS = [
    ('tteokbokki', 'Tteokbokki', 5000),
    ('hotteok', 'Hotteok', 2000),
    ('bungeoppang', 'Bungeoppang', 1500),
    ('dakkochi', 'Dakkochi skewer', 4000),
    ('mandu', 'Mandu portion', 5500),
    ('gimbap', 'Gimbap roll', 4500),
    ('twigim', 'Twigim (3 pieces)', 4500),
    ('eggbread', 'Egg bread', 3000),
    ('corn_dog', 'Corn dog', 3500),
    ('ramyeon', 'Cup ramyeon', 2000),
]


def builder():
    items = ''.join(
        f'<li><label><input type="checkbox" data-snack="{k}" data-price="{p}"> '
        f'<span>{n}</span> <em>≈ ₩{p:,}</em></label></li>' for k, n, p in BUILDER_ITEMS)
    return (
        '<section class="v3-builder" aria-labelledby="v3-builder-title">'
        '<h2 id="v3-builder-title">Snack-crawl budget builder</h2>'
        '<p class="v3-check-intro">Tick what you would actually buy. The total uses mid-range '
        'estimates from the table above; your ticks stay in this browser.</p>'
        f'<ul class="v3-builder-list">{items}</ul>'
        '<p class="v3-builder-total" role="status" aria-live="polite">Estimated total: <strong>₩0</strong></p>'
        '<div class="v3-check-foot"><button type="button" class="v3-check-reset" data-builder-reset>Clear</button></div>'
        '<p class="v3-note">One snack crawl of three to four items usually lands between ₩12,000 and '
        '₩20,000 per person. Add a drink and a dessert and it climbs.</p></section>'
        '<script>(function(){var root=document.querySelector(".v3-builder");if(!root)return;'
        'var KEY="bites.snackbudget.v3";var boxes=[].slice.call(root.querySelectorAll("input[data-snack]"));'
        'var out=root.querySelector(".v3-builder-total strong");var saved={};'
        'try{saved=JSON.parse(localStorage.getItem(KEY)||"{}")||{}}catch(e){saved={}}'
        'function paint(){var total=0;boxes.forEach(function(b){if(b.checked)total+=Number(b.dataset.price)||0});'
        'out.textContent="₩"+total.toLocaleString("en-US")}'
        'boxes.forEach(function(b){b.checked=!!saved[b.dataset.snack];b.addEventListener("change",function(){'
        'saved[b.dataset.snack]=b.checked;try{localStorage.setItem(KEY,JSON.stringify(saved))}catch(e){}paint()})});'
        'var reset=root.querySelector("[data-builder-reset]");if(reset)reset.addEventListener("click",function(){'
        'boxes.forEach(function(b){b.checked=false});saved={};try{localStorage.removeItem(KEY)}catch(e){}paint()});'
        'paint()})();</script>')


def price_body():
    return (
        '<div class="disclosure">Disclosure: This post contains affiliate links. If you book through them, '
        'I may earn a small commission at no extra cost to you.</div>'
        '<h1>Seoul Street Food Prices: What 15 Snacks Actually Cost</h1>'
        '<img class="article-hero-img" src="https://images.unsplash.com/photo-1541696432-82c6da8ce7bf?auto=format&amp;fit=crop&amp;w=1200&amp;q=80" '
        'alt="Food stalls at a busy Korean market" width="1200" height="800" loading="lazy" decoding="async">'
        '<p>Street food is the cheapest way to eat well in Seoul, but the same tteokbokki can cost '
        '₩4,000 at a neighbourhood market and ₩7,000 on a tourist street. This page puts typical ranges '
        'in one place, explains what moves the price, and gives you a builder to estimate a whole '
        'evening before you spend it.</p>'
        '<p><strong>How to read the prices:</strong> they are indicative 2026–27 planning ranges in '
        'Korean won, collected from market and tourist-street norms. Vendors set their own prices and '
        'change them with costs and season — always check the sign or ask.</p>'
        '<h2>The price table</h2>'
        + price_table() +
        '<h2>Why the same snack costs more in one place</h2>'
        '<ul>'
        '<li><strong>Location.</strong> Myeongdong, Hongdae and Insadong main streets carry the highest '
        'rents, so expect the top of each range. Neighbourhood markets such as Mangwon and Tongin sit '
        'lower.</li>'
        '<li><strong>Portion and format.</strong> A market cup of tteokbokki is not the same size as a '
        'plate at a sit-down bunsik shop, and a set of five bungeoppang beats buying them singly.</li>'
        '<li><strong>Season.</strong> Bungeoppang, hotteok and roasted chestnuts are winter food — they '
        'disappear in summer, and the first cold snap can nudge prices up.</li>'
        '<li><strong>Add-ons.</strong> Cheese, extra sauce, a drink or a paper tray can each add '
        '₩500–2,000.</li>'
        '<li><strong>Tourist tax in plain sight.</strong> A menu with photos and English translations '
        'often costs a little more. The stall next to it with a hand-written sign may not.</li>'
        '</ul>'
        + builder() +
        '<h2>How to pay at a Seoul street stall</h2>'
        '<ul>'
        '<li>Most carts and market stalls take cash; some now accept cards or mobile pay. Assume cash '
        'and keep notes under ₩10,000.</li>'
        '<li>No tipping. The price on the sign is the price you pay.</li>'
        '<li>Pay before you eat at a cart, after you eat at a market table — watch what the next '
        'customer does if unsure.</li>'
        '<li>Ask the price before pointing, especially for seafood or meat by weight.</li>'
        '</ul>'
        '<h2>Three realistic budgets</h2>'
        '<div class="table-box"><table><thead><tr><th>Plan</th><th>What it buys</th><th>Per person</th></tr></thead>'
        '<tbody>'
        '<tr><td>Light snack crawl</td><td>Two or three items: tteokbokki, hotteok, twigim</td><td>₩9,000–14,000</td></tr>'
        '<tr><td>Dinner crawl</td><td>Five or six items plus a drink, shared</td><td>₩18,000–28,000</td></tr>'
        '<tr><td>Market feast</td><td>Bindaetteok, mandu, gimbap, dessert, drinks for two</td><td>₩30,000–45,000 for two</td></tr>'
        '</tbody></table></div>'
        '<h2>Frequently asked questions</h2>'
        '<details><summary>Is street food in Seoul cheaper than restaurants?</summary>'
        '<p>Usually yes for snacks: one or two items cost less than a sit-down meal. A full street-food '
        'dinner with several items and drinks can cost as much as a simple restaurant meal.</p></details>'
        '<details><summary>Do I need cash for street food?</summary>'
        '<p>Carry cash. Many carts and smaller stalls are cash-only or have a card minimum, and market '
        'vendors may prefer notes over large bills.</p></details>'
        '<details><summary>Can I negotiate the price?</summary>'
        '<p>Not usually at food stalls. Prices are set per item; asking for a discount is uncommon. '
        'Buying a set (five bungeoppang, a larger portion) is the normal way to pay less per piece.</p></details>'
        '<details><summary>Are the prices here current?</summary>'
        '<p>No. They are planning ranges for 2026–27, not live quotes. Check the stall sign or ask '
        'before ordering, and expect tourist areas to sit at the top of each range.</p></details>'
        '<p>Related reading: <a href="./seoul-must-eat-dishes-index.html">the 15-dish price index</a>, '
        '<a href="./seoul-traditional-markets-street-food-guide.html">which of the four big markets fits your trip</a>, '
        'and <a href="./korean-convenience-store-food-hacks.html">convenience-store combos under ₩10,000</a>.</p>'
    )


SOLO_ROWS = [
    ('Gukbap (국밥)', 'Rice in a hot soup — the classic solo meal', 'Any neighbourhood; 24-hour shops near stations', 'One bowl, no minimum'),
    ('Kalguksu (칼국수)', 'Hand-cut noodles, usually in a one-person bowl', 'Myeongdong, Jongno, market alleys', 'One bowl; mandu on the side'),
    ('Bunsik (분식)', 'Tteokbokki, twigim, gimbap — counter seating', 'Near schools, markets, subway exits', 'Order at the counter, eat fast'),
    ('Dosirak / convenience store', 'Boxed meal, cup ramyeon, triangle gimbap', 'Every block', 'Pay first, then use the microwave'),
    ('Department-store food hall', 'Many counters, trays, tables for one', 'Lotte, Shinsegae, Hyundai (main branches)', 'Order at each counter, carry a tray'),
    ('Counter BBQ', 'Single-portion grilled meat sets', 'Hongdae, Jongno, Gangnam', 'Ask for 1인분 (one portion)'),
    ('Sushi / ramen counter', 'Set meals served at a counter', 'Myeongdong, Gangnam, department stores', 'Sets are built for one'),
    ('Jjigae / stew set (백반)', 'Home-style plate with rice and soup', 'Office districts, Jongno', 'One order includes rice and sides'),
]


def solo_table():
    rows = ''.join(
        f'<tr><td><strong>{a}</strong></td><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a, b, c, d in SOLO_ROWS)
    return ('<div class="table-box"><table><caption>Solo-friendly formats in Seoul</caption>'
            '<thead><tr><th>Format</th><th>What it is</th><th>Where to look</th><th>How to order</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def solo_body():
    return (
        '<div class="disclosure">Disclosure: This post contains affiliate links. If you book through them, '
        'I may earn a small commission at no extra cost to you.</div>'
        '<h1>Solo Dining in Seoul: Where to Eat Alone Without the Awkward</h1>'
        '<img class="article-hero-img" src="https://images.unsplash.com/photo-1590301157890-4810ed352733?auto=format&amp;fit=crop&amp;w=1200&amp;q=80" '
        'alt="A single bowl of Korean soup with side dishes" width="1200" height="800" loading="lazy" decoding="async">'
        '<p>Eating alone in Seoul is normal. Korea has one of the highest rates of single-person '
        'households in the world, and the city filled the gap: one-bowl restaurants, kiosk ordering, '
        'counter seats, single-portion barbecue sets and food halls built for trays. The only real '
        'obstacles are a few minimum-order rules and a habit of sharing dishes.</p>'
        '<p>This guide shows which formats work for one person, how to order without a second diner, '
        'and where to sit so nobody has to move a table for you.</p>'
        '<h2>Eight formats that work for one</h2>'
        + solo_table() +
        '<h2>How to order for one person</h2>'
        '<ul>'
        '<li><strong>Say the number of people.</strong> “한 명이요” (han myeong-i-yo) means “one person”. '
        'Staff will point you to a single seat or a small table.</li>'
        '<li><strong>Ask for one portion.</strong> “1인분” (il-in-bun) is one serving. At barbecue and '
        'some stew restaurants the minimum is two portions — ask before you sit: '
        '“1인분도 되나요?” (il-in-bun-do doe-na-yo?).</li>'
        '<li><strong>Use the kiosk.</strong> Many bunsik and fast-food shops have a touchscreen at the '
        'entrance with an English option. Order, pay by card, take the number ticket.</li>'
        '<li><strong>Pay first when there is a counter.</strong> Bunsik shops, food halls and market '
        'stalls usually take payment before or right after you order.</li>'
        '<li><strong>Water and sides are often self-service.</strong> Look for a water dispenser and a '
        'banchan station instead of waiting for staff.</li>'
        '</ul>'
        '<h2>Three solo days that actually work</h2>'
        '<div class="table-box"><table><thead><tr><th>Meal</th><th>Plan</th><th>Budget</th></tr></thead><tbody>'
        '<tr><td>Breakfast</td><td>Bakery or convenience store near your first sight; coffee to go</td><td>₩5,000–9,000</td></tr>'
        '<tr><td>Lunch</td><td>Gukbap or kalguksu in a busy neighbourhood shop — quick table turnover</td><td>₩9,000–13,000</td></tr>'
        '<tr><td>Dinner</td><td>Counter BBQ single portion or a jjigae set with rice and banchan</td><td>₩15,000–25,000</td></tr>'
        '</tbody></table></div>'
        '<h2>Solo-dining etiquette that keeps it easy</h2>'
        '<ul>'
        '<li>At lunch peak (11:30–13:00) shops want tables turning over. Eat, pay and go; linger over '
        'coffee instead.</li>'
        '<li>Return your tray at food halls, cafés and some bunsik shops — look for the return shelf.</li>'
        '<li>Don’t spread bags across an empty chair in a full shop.</li>'
        '<li>Ordering a shared dish alone is fine, but ask for a smaller size if one exists.</li>'
        '<li>A table bell (호출벨) gets attention faster than waving.</li>'
        '</ul>'
        '<h2>Show to staff</h2>'
        '<ul>'
        '<li><strong>한 명이요.</strong> One person, please.</li>'
        '<li><strong>1인분도 되나요?</strong> Is one portion okay?</li>'
        '<li><strong>혼자 왔어요.</strong> I came alone.</li>'
        '<li><strong>여기 앉아도 돼요?</strong> May I sit here?</li>'
        '<li><strong>계산은 어디서 해요?</strong> Where do I pay?</li>'
        '</ul>'
        '<h2>Frequently asked questions</h2>'
        '<details><summary>Is it rude to eat alone in Korea?</summary>'
        '<p>No. Solo dining is common, especially at lunch and in one-bowl restaurants. Some barbecue '
        'and large-plate restaurants set a two-portion minimum, which is a portion rule rather than a '
        'comment on you.</p></details>'
        '<details><summary>Can I eat Korean BBQ alone?</summary>'
        '<p>Sometimes. Look for single-portion lunch sets, “1인 식사” signs or counter-style barbecue. '
        'Elsewhere the minimum may be two servings — ask before sitting.</p></details>'
        '<details><summary>Do I need to book a table for one?</summary>'
        '<p>Rarely for casual food. Popular dinner restaurants and tasting-menu places may not take '
        'single bookings, so call ahead or go at opening.</p></details>'
        '<details><summary>How much should a solo meal cost?</summary>'
        '<p>A one-bowl lunch is typically ₩9,000–14,000; a counter barbecue or stew set dinner runs '
        '₩15,000–25,000. Convenience-store meals land under ₩9,000.</p></details>'
        '<p>Related reading: <a href="./seoul-breakfast-food-guide.html">breakfast before sightseeing</a>, '
        '<a href="./seoul-korean-noodle-guide.html">which noodles to order</a>, and '
        '<a href="./seoul-food-culture-and-etiquette-guide.html">the no-tipping rules</a>.</p>'
    )


PAGES = {
    'seoul-street-food-prices-guide': (
        'Seoul Street Food Prices: What 15 Snacks Cost in 2027',
        'Indicative 2026–27 price ranges for 15 Seoul street foods, why tourist areas charge more, '
        'how to pay at a stall, and a snack-crawl budget builder.',
        price_body),
    'solo-dining-in-seoul-guide': (
        'Solo Dining in Seoul: Where to Eat Alone',
        'Where and how to eat alone in Seoul: solo-friendly formats, single-portion ordering, '
        'counter seats, kiosks, three sample days and Korean phrases.',
        solo_body),
}


def main():
    for slug, (title, desc, body) in PAGES.items():
        (ROOT / f'{slug}.html').write_text(page(title, desc, slug, body()), encoding='utf-8')
        print('wrote', slug)


if __name__ == '__main__':
    main()
