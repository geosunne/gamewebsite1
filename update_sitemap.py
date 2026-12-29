#!/usr/bin/env python3
from collections import defaultdict
import json
import os
from pathlib import Path
import re
from xml.sax.saxutils import escape
from catalog_quality import legacy_category_redirects
from longtail_matrix import GEO_STATIC_PAGES as STATIC_PAGES
from site_content_dates import update_content_dates

INDEXNOW_KEY_FILE = "indexnow_key.txt"
SITEMAP_EXCLUSIONS_FILE = "sitemap_excluded_games.json"
BASE_URL = "https://btwgame.com"
MAX_SITEMAP_GAMES = 300
MIN_GAMES_PER_CATEGORY = 3

INFO_STATIC_PATHS = {"/about", "/contact", "/privacy", "/terms", "/editorial-policy"}


def extract_best_hub_top_pick_slugs(static_dir="static_html"):
    """Collect flagship game slugs featured in the Top 6 Picks tables of /best/* pages."""
    best_dir = Path(static_dir) / "best"
    slugs = set()
    if not best_dir.is_dir():
        return slugs
    table_re = re.compile(r'<table[^>]*class="[^"]*picks-table[^"]*"[^>]*>(.*?)</table>', re.S | re.I)
    href_re = re.compile(r'href="/games/([a-z0-9-]+)"', re.I)
    for html_file in sorted(best_dir.glob("*.html")):
        html = html_file.read_text(encoding="utf-8", errors="ignore")
        for table_html in table_re.findall(html):
            slugs.update(href_re.findall(table_html))
    return slugs


def score_sitemap_game(game):
    """Deterministic quality and popularity score for curated sitemap inclusion."""
    controls = game.get("controls")
    has_controls = isinstance(controls, dict) and bool(controls)
    controls_recorded = game.get("controls_status") == "recorded"
    upvotes = float(game.get("source_upvotes") or 0)
    popularity = float(game.get("source_popularity") or 0)
    local_plays = float(game.get("total_plays") or 0)
    rating = float(game.get("source_rating") or game.get("rating") or 0)
    desc_text = (game.get("long_description") or game.get("description") or "").strip()
    rich_desc = 1 if len(desc_text) >= 120 else 0
    is_featured = 1 if (game.get("is_featured") or game.get("featured")) else 0

    return (
        1 if controls_recorded else 0,
        1 if has_controls else 0,
        is_featured,
        rich_desc,
        max(upvotes, popularity, local_plays),
        rating,
        len(desc_text),
    )


def select_curated_sitemap_games(
    games,
    excluded_slugs,
    max_games=MAX_SITEMAP_GAMES,
    static_dir="static_html",
):
    """Select a bounded, high-signal set of flagship games for sitemap.xml.

    Priority order:
    1. Featured games and Top 6 Picks linked from /best/* long-tail hubs.
    2. Top games in each active category (MIN_GAMES_PER_CATEGORY per category).
    3. Highest-scoring remaining eligible games up to `max_games`.
    """
    eligible = []
    seen = set()
    for game in games:
        slug = game.get("slug")
        if not slug or slug in seen or slug in excluded_slugs:
            continue
        if game.get("controls_status") == "not_confirmed":
            continue
        seen.add(slug)
        eligible.append(game)

    if len(eligible) <= max_games:
        return sorted(eligible, key=lambda g: (score_sitemap_game(g), g["slug"]), reverse=True)

    hub_pick_slugs = extract_best_hub_top_pick_slugs(static_dir)
    ranked = sorted(eligible, key=lambda g: score_sitemap_game(g), reverse=True)
    # Break exact score ties deterministically by slug ascending
    ranked = sorted(eligible, key=lambda g: tuple(-x for x in score_sitemap_game(g)) + (g["slug"],))

    selected = []
    selected_slugs = set()

    def add_game(game):
        if len(selected) >= max_games:
            return False
        slug = game["slug"]
        if slug in selected_slugs:
            return False
        selected.append(game)
        selected_slugs.add(slug)
        return True

    # Tier 1: Featured games & /best/* Top 6 Picks
    for game in ranked:
        if game["slug"] in hub_pick_slugs or game.get("is_featured") or game.get("featured"):
            add_game(game)

    # Tier 2: Category coverage guarantee
    by_category = defaultdict(list)
    for game in ranked:
        cat = (game.get("category_name") or "Other").strip() or "Other"
        by_category[cat].append(game)

    for cat in sorted(by_category):
        cat_count = sum(1 for g in selected if ((g.get("category_name") or "Other").strip() or "Other") == cat)
        for game in by_category[cat]:
            if cat_count >= MIN_GAMES_PER_CATEGORY or len(selected) >= max_games:
                break
            if add_game(game):
                cat_count += 1

    # Tier 3: Global quality/popularity fill
    for game in ranked:
        if len(selected) >= max_games:
            break
        add_game(game)

    return selected


def _url_metadata(url, base_url=BASE_URL):
    path = url.removeprefix(base_url)
    if path == "/":
        return "daily", "1.0"
    if path == "/games":
        return "daily", "0.9"
    if path.startswith("/best/"):
        return "weekly", "0.9"
    if path.startswith("/categories/"):
        return "weekly", "0.85"
    if path in INFO_STATIC_PATHS:
        return "monthly", "0.6"
    return "weekly", "0.7"


def _write_urlset_xml(output_path, urls, modified_dates, base_url=BASE_URL):
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for url in urls:
            changefreq, priority = _url_metadata(url, base_url)
            f.write('    <url>\n')
            f.write(f'        <loc>{escape(url)}</loc>\n')
            modified = modified_dates.get(url.removeprefix(base_url))
            if modified:
                f.write(f'        <lastmod>{modified}</lastmod>\n')
            f.write(f'        <changefreq>{changefreq}</changefreq>\n')
            f.write(f'        <priority>{priority}</priority>\n')
            f.write('    </url>\n')
        f.write('</urlset>\n')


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

    # Build tiered URL inventories
    base_url = BASE_URL
    core_urls = [
        f"{base_url}/",
        f"{base_url}/games",
    ]
    for path in STATIC_PAGES:
        core_urls.append(f"{base_url}{path}")
    for category in categories:
        core_urls.append(f"{base_url}/categories/{category['slug']}")

    curated_games = select_curated_sitemap_games(
        games,
        excluded_slugs,
        max_games=MAX_SITEMAP_GAMES,
        static_dir="static_html",
    )
    game_urls = [f"{base_url}/games/{game['slug']}" for game in curated_games]
    urls = core_urls + game_urls

    # Write sitemap.txt
    with open('static_html/sitemap.txt', 'w', encoding='utf-8') as f:
        for url in urls:
            f.write(url + '\n')

    print(f"Updated sitemap.txt with {len(urls)} URLs")
    print(f"  - 2 main pages")
    print(f"  - {len(STATIC_PAGES)} static GEO pages")
    print(f"  - {len(categories)} category pages")
    print(
        f"  - {len(curated_games)} curated flagship game pages "
        f"(cap={MAX_SITEMAP_GAMES}, {len(games) - len(curated_games)} omitted from sitemap)"
    )

    modified_dates = update_content_dates()
    _write_urlset_xml('static_html/sitemap-core.xml', core_urls, modified_dates, base_url)
    _write_urlset_xml('static_html/sitemap-games.xml', game_urls, modified_dates, base_url)
    _write_urlset_xml('static_html/sitemap.xml', urls, modified_dates, base_url)

    print(
        f"Updated sitemap.xml ({len(urls)} URLs), "
        f"sitemap-core.xml ({len(core_urls)} URLs), "
        f"and sitemap-games.xml ({len(game_urls)} URLs)"
    )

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
