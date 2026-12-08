#!/usr/bin/env python3
"""Ping IndexNow with the site's sitemap URLs (safe to run after a publish).

The key is detected from the 32-character hex .txt file at the repo root, whose
content must equal its filename. Failures are reported but never raise, so a
publish task is not blocked by a search-engine API.

Run: python3 scripts/submit_indexnow.py [url ...]
"""
from pathlib import Path
import json
import re
import sys
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
SITEMAP = ROOT / 'sitemap.xml'


def key_info():
    for path in sorted(ROOT.glob('*.txt')):
        stem = path.stem
        if re.fullmatch(r'[0-9a-f]{32}', stem) and path.read_text().strip() == stem:
            return stem, path.name
    return None, None


def live(urls):
    """Keep only URLs that already answer 200: IndexNow rejects the whole batch if one
    URL is not live yet, and the daily job pings before GitHub Pages publishes."""
    ok = []
    for url in urls:
        try:
            req = urllib.request.Request(url, method='HEAD')
            with urllib.request.urlopen(req, timeout=10) as resp:
                if resp.status == 200:
                    ok.append(url)
        except Exception:
            continue
    return ok


def main():
    key, name = key_info()
    if not key:
        print('indexnow: no key file found')
        return 1
    urls = sys.argv[1:]
    if not urls:
        if not SITEMAP.exists():
            print('indexnow: no sitemap')
            return 1
        urls = [u.strip() for u in re.findall(r'<loc>(.*?)</loc>', SITEMAP.read_text(encoding='utf-8'))]
    urls = live(urls)
    if not urls:
        print('indexnow: no live URLs to submit')
        return 0
    host = urls[0].split('/')[2]
    # The key file lives at the site root, which is not always the checkout folder's
    # name (a copy checked out as another directory produced the wrong keyLocation).
    site_base = urls[0].rsplit('/', 1)[0] + '/'
    key_location = f'{site_base}{name}'
    payload = {'host': host, 'key': key, 'keyLocation': key_location, 'urlList': urls}
    req = urllib.request.Request('https://api.indexnow.org/indexnow',
                                 data=json.dumps(payload).encode(),
                                 headers={'Content-Type': 'application/json; charset=utf-8'})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            print(f'indexnow: {resp.status} for {len(urls)} URLs')
            return 0
    except urllib.error.HTTPError as exc:
        try:
            body = exc.read().decode('utf-8', 'replace')[:300]
        except Exception:
            body = ''
        print(f'indexnow: HTTP {exc.code} {body}'.rstrip())
    except Exception as exc:  # network is best-effort
        print(f'indexnow: {exc}')
    return 1


if __name__ == '__main__':
    sys.exit(main())
