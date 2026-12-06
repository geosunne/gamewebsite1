"""Regression tests for Phase 1 & Phase 2 GEO and SEO upgrades."""
import json
import shutil
import subprocess
import threading
import unittest
import urllib.request
import xml.etree.ElementTree as ET
from http.server import ThreadingHTTPServer
from pathlib import Path

from bs4 import BeautifulSoup

from generate_static_pages import BEST_PAGE_DEFINITIONS, build_unique_page_title
from serve_static import StaticHTTPRequestHandler


class GeoSeoUpgradeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path("static_html")
        cls.games = json.loads((cls.root / "all_games.json").read_text(encoding="utf-8"))["games"]
        cls.categories = json.loads((cls.root / "categories.json").read_text(encoding="utf-8"))

    def test_robots_declares_content_signal_and_allows_ai_crawlers(self):
        robots = (self.root / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("Content-Signal: search=yes,ai-input=yes,ai-train=yes,use=full", robots)
        self.assertIn("Allow: /assets/data/catalog-index.json", robots)
        self.assertIn("Disallow: /md/", robots)
        for bot in (
            "OAI-SearchBot",
            "ChatGPT-User",
            "GPTBot",
            "PerplexityBot",
            "Perplexity-User",
            "ClaudeBot",
            "Claude-SearchBot",
            "Claude-User",
            "Google-Extended",
            "Applebot-Extended",
        ):
            self.assertIn(f"User-agent: {bot}", robots)

    def test_llms_files_cover_all_categories_and_best_pages(self):
        llms = (self.root / "llms.txt").read_text(encoding="utf-8")
        llms_full = (self.root / "llms-full.txt").read_text(encoding="utf-8")
        self.assertIn("https://btwgame.com/llms-full.txt", llms)
        self.assertGreater(len(llms_full), 5000)
        for category in self.categories:
            url = f"https://btwgame.com/categories/{category['slug']}"
            self.assertIn(url, llms)
            self.assertIn(url, llms_full)
        for definition in BEST_PAGE_DEFINITIONS:
            url = f"https://btwgame.com/best/{definition['slug']}"
            self.assertIn(url, llms)
            self.assertIn(url, llms_full)

    def test_sitemap_excludes_llms_txt_and_includes_new_best_pages(self):
        tree = ET.parse(self.root / "sitemap.xml")
        urls = {node.text for node in tree.iter() if node.tag.endswith("}loc")}
        self.assertNotIn("https://btwgame.com/llms.txt", urls)
        for slug in ("unblocked-games", "two-player-games", "io-games"):
            self.assertIn(f"https://btwgame.com/best/{slug}", urls)

    def test_headers_and_manifest_are_valid(self):
        headers = (self.root / "_headers").read_text(encoding="utf-8")
        for expected in (
            "/llms.txt",
            "/llms-full.txt",
            "/site.webmanifest",
            "/md/*",
            "/404",
            "X-Robots-Tag: noindex, follow",
            "Cache-Control: no-store",
            "Content-Type: text/markdown; charset=utf-8",
            "Content-Type: application/manifest+json; charset=utf-8",
            'Link: </llms.txt>; rel="alternate"; type="text/markdown", </sitemap.xml>; rel="sitemap"',
        ):
            self.assertIn(expected, headers)

        manifest = json.loads((self.root / "site.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual(manifest["short_name"], "BTW game")
        self.assertEqual(manifest["start_url"], "/")
        self.assertEqual({icon["sizes"] for icon in manifest["icons"]}, {"96x96", "180x180", "512x512"})
        self.assertTrue(Path("static/site.webmanifest").is_file())

    def test_discovery_links_and_unified_navigation_across_page_types(self):
        pages = [
            self.root / "index.html",
            self.root / "games.html",
            self.root / "about.html",
            self.root / "editorial-policy.html",
            self.root / "best/unblocked-games.html",
            self.root / "categories/puzzle.html",
            self.root / "games/space-waves.html",
        ]
        for path in pages:
            soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
            self.assertIsNotNone(soup.find("link", attrs={"rel": "manifest", "href": "/site.webmanifest"}), path)
            self.assertIsNotNone(
                soup.find("link", attrs={"rel": "alternate", "type": "text/markdown", "href": "https://btwgame.com/llms.txt"}),
                path,
            )
            nav_hrefs = [a["href"] for a in soup.select("header .nav-links a")]
            self.assertEqual(
                nav_hrefs,
                ["/", "/games", "/best/free-online-games", "/best/unblocked-games", "/games?filter=new"],
                path,
            )
            footer_hrefs = {a["href"] for a in soup.select("footer .footer-links a")}
            for required in (
                "/best/free-online-games",
                "/best/unblocked-games",
                "/best/browser-games-for-school",
                "/best/two-player-games",
                "/best/io-games",
                "/about",
                "/editorial-policy",
                "/contact",
                "/privacy",
                "/terms",
            ):
                self.assertIn(required, footer_hrefs, f"{path} missing footer link {required}")

    def test_schema_breadcrumbs_and_entity_links(self):
        home_soup = BeautifulSoup((self.root / "index.html").read_text(encoding="utf-8"), "html.parser")
        home_schemas = [json.loads(s.string) for s in home_soup.select('script[type="application/ld+json"]')]
        website = next(s for s in home_schemas if s.get("@type") == "WebSite")
        self.assertEqual(website["@id"], "https://btwgame.com/#website")
        self.assertEqual(website["publisher"]["@id"], "https://btwgame.com/#organization")

        for category in self.categories:
            soup = BeautifulSoup((self.root / "categories" / f"{category['slug']}.html").read_text(encoding="utf-8"), "html.parser")
            schemas = [json.loads(s.string) for s in soup.select('script[type="application/ld+json"]')]
            types = {s.get("@type") for s in schemas}
            self.assertTrue({"CollectionPage", "ItemList", "BreadcrumbList", "FAQPage"}.issubset(types), category["slug"])
            col = next(s for s in schemas if s.get("@type") == "CollectionPage")
            self.assertEqual(col["publisher"]["@id"], "https://btwgame.com/#organization")

        for definition in BEST_PAGE_DEFINITIONS:
            path = self.root / "best" / f"{definition['slug']}.html"
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("no accounts", text.lower(), definition["slug"])
            self.assertNotIn("without downloads or accounts", text.lower(), definition["slug"])
            soup = BeautifulSoup(text, "html.parser")
            schemas = [json.loads(s.string) for s in soup.select('script[type="application/ld+json"]')]
            types = {s.get("@type") for s in schemas}
            self.assertTrue({"CollectionPage", "ItemList", "BreadcrumbList", "FAQPage"}.issubset(types), definition["slug"])

    def test_phase2_titles_home_h1_and_page_weight_reduction(self):
        home = BeautifulSoup((self.root / "index.html").read_text(encoding="utf-8"), "html.parser")
        self.assertEqual(home.title.string.strip(), "BTW game - Play Free Online Browser Games")
        self.assertEqual([h1.get_text(strip=True) for h1 in home.find_all("h1")], ["Free Online Browser Games"])

        sample_title = build_unique_page_title("Space Waves", "Arcade")
        self.assertLessEqual(len(sample_title), 60)
        self.assertIn("Play Space Waves Online Free", sample_title)
        self.assertNotIn("browser guide and quick play notes", sample_title.lower())

        games_html_path = self.root / "games.html"
        self.assertLess(games_html_path.stat().st_size, 400_000)
        catalog_index = json.loads((self.root / "assets/data/catalog-index.json").read_text(encoding="utf-8"))
        self.assertEqual(len(catalog_index), len(self.games))
        self.assertTrue(all("cats" in entry for entry in catalog_index[:20]))

        puzzle_soup = BeautifulSoup((self.root / "categories/puzzle.html").read_text(encoding="utf-8"), "html.parser")
        self.assertLessEqual(len(puzzle_soup.select("#categoryGamesGrid .game-card")), 96)
        self.assertIsNotNone(puzzle_soup.find(id="categoryLoadMoreBtn"))
        self.assertIsNotNone(puzzle_soup.select_one("details.catalog-link-index"))

        self.assertFalse((self.root / ".DS_Store").exists())
        self.assertFalse((self.root / "README.md").exists())

    def test_edge_worker_supports_markdown_negotiation_and_retired_404(self):
        routes = json.loads((self.root / "_routes.json").read_text(encoding="utf-8"))["include"]
        self.assertLessEqual(len(routes), 100)
        for route in ("/", "/games", "/best/*", "/categories/*", "/about"):
            self.assertIn(route, routes)

        node = shutil.which("node")
        self.assertIsNotNone(node)
        script = r"""
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const workerPath = process.argv[1];
const rootDir = path.dirname(workerPath);
const code = fs.readFileSync(workerPath, 'utf8');
const {default: worker} = await import('data:text/javascript;base64,' + Buffer.from(code).toString('base64'));

const env = {
  ASSETS: {
    async fetch(request) {
      const p = new URL(request.url).pathname;
      if (p === '/404') {
        return new Response('<h1>Page not found</h1>', {status: 200, headers: {'Content-Type': 'text/html'}});
      }
      if (p.startsWith('/md/')) {
        const file = path.join(rootDir, p.slice(1));
        if (fs.existsSync(file)) {
          return new Response(fs.readFileSync(file, 'utf8'), {
            status: 200,
            headers: {'Content-Type': 'text/markdown; charset=utf-8', 'X-Robots-Tag': 'noindex, follow'},
          });
        }
        return new Response('Not found', {status: 404});
      }
      return new Response('<html><body>HTML</body></html>', {status: 200, headers: {'Content-Type': 'text/html; charset=utf-8'}});
    }
  }
};

for (const route of ['/', '/games', '/about', '/best/unblocked-games', '/categories/puzzle']) {
  const mdRes = await worker.fetch(new Request('https://btwgame.com' + route, {headers: {'Accept': 'text/markdown'}}), env);
  assert.equal(mdRes.status, 200, route);
  assert.equal(mdRes.headers.get('Content-Type'), 'text/markdown; charset=utf-8', route);
  assert.equal(mdRes.headers.get('Vary'), 'Accept', route);
  assert.ok((mdRes.headers.get('Link') || '').includes('rel="alternate"'), route);
  assert.equal(mdRes.headers.get('X-Robots-Tag'), null, route);
  const body = await mdRes.text();
  assert.ok(body.startsWith('# '), route);

  const htmlRes = await worker.fetch(new Request('https://btwgame.com' + route, {headers: {'Accept': 'text/html,application/xhtml+xml'}}), env);
  assert.equal(htmlRes.status, 200, route);
  assert.ok(htmlRes.headers.get('Content-Type').includes('text/html'), route);
  assert.equal(htmlRes.headers.get('Vary'), 'Accept', route);
  assert.ok((htmlRes.headers.get('Link') || '').includes('rel="sitemap"'), route);
}

const retiredRes = await worker.fetch(new Request('https://btwgame.com/games/epic-mine', {headers: {'Accept': 'text/markdown'}}), env);
assert.equal(retiredRes.status, 404);
assert.equal(retiredRes.headers.get('X-Robots-Tag'), 'noindex, follow');
assert.equal(retiredRes.headers.get('Cache-Control'), 'no-store');
"""
        subprocess.run([node, "--input-type=module", "-e", script, str((self.root / "_worker.js").resolve())], check=True)


class LocalMarkdownServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), StaticHTTPRequestHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_local_server_serves_markdown_manifest_and_catalog_index(self):
        req = urllib.request.Request(self.base + "/best/unblocked-games", headers={"Accept": "text/markdown"})
        with urllib.request.urlopen(req) as resp:
            self.assertEqual(resp.status, 200)
            self.assertIn("text/markdown", resp.headers["Content-Type"])
            self.assertEqual(resp.headers["Vary"], "Accept")
            self.assertIn(b"# Best unblocked browser games", resp.read())

        with urllib.request.urlopen(self.base + "/llms-full.txt") as resp:
            self.assertEqual(resp.status, 200)
            self.assertIn("text/markdown", resp.headers["Content-Type"])

        with urllib.request.urlopen(self.base + "/site.webmanifest") as resp:
            self.assertEqual(resp.status, 200)
            self.assertIn("application/manifest+json", resp.headers["Content-Type"])

        with urllib.request.urlopen(self.base + "/assets/data/catalog-index.json") as resp:
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read().decode("utf-8"))
            self.assertGreater(len(data), 2000)


if __name__ == "__main__":
    unittest.main()
