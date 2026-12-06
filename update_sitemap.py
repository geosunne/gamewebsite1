#!/usr/bin/env python3
import json
import os
from xml.sax.saxutils import escape
from catalog_quality import legacy_category_redirects
from site_content_dates import update_content_dates

STATIC_PAGES = [
    "/about",
    "/contact",
    "/privacy",
    "/terms",
    "/editorial-policy",
    "/best/free-online-games",
    "/best/unblocked-games",
    "/best/browser-games-for-school",
    "/best/quick-games",
    "/best/mobile-browser-games",
    "/best/no-download-games",
    "/best/two-player-games",
    "/best/io-games",
]
INDEXNOW_KEY_FILE = "indexnow_key.txt"
SITEMAP_EXCLUSIONS_FILE = "sitemap_excluded_games.json"

def update_indexnow_key_file():
    if not os.path.exists(INDEXNOW_KEY_FILE):
        print(f"IndexNow key file {INDEXNOW_KEY_FILE} not found, skipping")
        return
    with open(INDEXNOW_KEY_FILE, 'r', encoding='utf-8') as f:
        key = f.read().strip()
    if not key:
        print(f"IndexNow key file {INDEXNOW_KEY_FILE} is empty, skipping")
        return
    with open(f"static_html/{key}.txt", 'w', encoding='utf-8') as f:
        f.write(key + "\n")
    print(f"Updated IndexNow key location: static_html/{key}.txt")

def update_sitemap():
    # Read updated games data
    with open('static_html/all_games.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Extract games array from the data structure
    games = data.get('games', []) if isinstance(data, dict) else data
    categories = []
    if os.path.exists('static_html/categories.json'):
        with open('static_html/categories.json', 'r', encoding='utf-8') as f:
            categories_data = json.load(f)
            categories = categories_data if isinstance(categories_data, list) else []

    exclusions = []
    if os.path.exists(SITEMAP_EXCLUSIONS_FILE):
        with open(SITEMAP_EXCLUSIONS_FILE, 'r', encoding='utf-8') as f:
            exclusions = json.load(f).get('excluded_games', [])
    excluded_slugs = {entry.get('slug') for entry in exclusions if entry.get('slug')}

    # Generate sitemap URLs
    base_url = "https://btwgame.com"
    urls = [
        f"{base_url}/",
        f"{base_url}/games"
    ]

    for path in STATIC_PAGES:
        urls.append(f"{base_url}{path}")

    # Add category URLs
    for category in categories:
        urls.append(f"{base_url}/categories/{category['slug']}")

    # Add game URLs
    for game in games:
        if game.get('slug') not in excluded_slugs:
            urls.append(f"{base_url}/games/{game['slug']}")

    # Write sitemap
    with open('static_html/sitemap.txt', 'w', encoding='utf-8') as f:
        for url in urls:
            f.write(url + '\n')

    print(f"Updated sitemap.txt with {len(urls)} URLs")
    print(f"  - 2 main pages")
    print(f"  - {len(STATIC_PAGES)} static GEO pages")
    print(f"  - {len(categories)} category pages")
    included_games = sum(1 for game in games if game.get('slug') not in excluded_slugs)
    print(f"  - {included_games} game pages ({len(games) - included_games} excluded after availability checks)")

    modified_dates = update_content_dates()
    with open('static_html/sitemap.xml', 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for index, url in enumerate(urls):
            priority = '1.0' if index == 0 else '0.9' if index == 1 else '0.8'
            changefreq = 'daily' if index < 2 else 'weekly'
            f.write('    <url>\n')
            f.write(f'        <loc>{escape(url)}</loc>\n')
            modified = modified_dates.get(url.removeprefix(base_url))
            if modified:
                f.write(f'        <lastmod>{modified}</lastmod>\n')
            f.write(f'        <changefreq>{changefreq}</changefreq>\n')
            f.write(f'        <priority>{priority}</priority>\n')
            f.write('    </url>\n')
        f.write('</urlset>\n')

    print(f"Updated sitemap.xml with {len(urls)} URLs")

    with open('static_html/_redirects', 'w', encoding='utf-8') as f:
        for source, target in legacy_category_redirects({category['slug'] for category in categories}).items():
            for suffix in ('', '.html', '/'):
                f.write(f'{source}{suffix} {target} 308\n')
        f.write('/index.html / 308\n')
        f.write('/games.html /games 308\n')
        f.write('/about.html /about 308\n')
        f.write('/contact.html /contact 308\n')
        f.write('/privacy.html /privacy 308\n')
        f.write('/terms.html /terms 308\n')
        f.write('/editorial-policy.html /editorial-policy 308\n')
        f.write('/best/:slug.html /best/:slug 308\n')
        f.write('/best/:slug/ /best/:slug 308\n')
        f.write('/categories/:slug.html /categories/:slug 308\n')
        f.write('/categories/:slug/ /categories/:slug 308\n')
        f.write('/games/:slug.html /games/:slug 308\n')
        f.write('/games/:slug/ /games/:slug 308\n')
        f.write('/games/jailbreak-prison-escapeâ /games/jailbreak-prison-escape 308\n')
        f.write('/games/jailbreak-prison-escapeâ.html /games/jailbreak-prison-escape 308\n')
        f.write('/games/jailbreak-prison-escape%C3%A2 /games/jailbreak-prison-escape 308\n')
        f.write('/games/jailbreak-prison-escape%C3%A2.html /games/jailbreak-prison-escape 308\n')

    print("Updated _redirects for legacy .html URLs")
    update_indexnow_key_file()

if __name__ == "__main__":
    update_sitemap()
