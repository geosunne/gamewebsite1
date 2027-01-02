"""Regression tests for the 23-page Long-Tail Keyword Content Matrix."""
import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from bs4 import BeautifulSoup

from flagship_game_guides import FLAGSHIP_GAME_GUIDES
from longtail_matrix import BEST_PAGE_DEFINITIONS, PILLAR_META


class LongTailMatrixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path("static_html")

    def test_all_23_longtail_best_pages_and_markdown_mirrors_exist(self):
        self.assertGreaterEqual(len(BEST_PAGE_DEFINITIONS), 30)
        seen_titles = set()
        seen_h1s = set()

        for definition in BEST_PAGE_DEFINITIONS:
            slug = definition["slug"]
            html_path = self.root / "best" / f"{slug}.html"
            md_path = self.root / "md" / "best" / f"{slug}.md"
            self.assertTrue(html_path.is_file(), f"Missing {html_path}")
            self.assertTrue(md_path.is_file(), f"Missing {md_path}")

            html = html_path.read_text(encoding="utf-8")
            soup = BeautifulSoup(html, "html.parser")
            title = soup.title.string.strip()
            h1 = soup.find("h1").get_text(strip=True)
            desc = soup.find("meta", attrs={"name": "description"})["content"].strip()

            self.assertNotIn(title, seen_titles, f"Duplicate title on {slug}")
            self.assertNotIn(h1, seen_h1s, f"Duplicate H1 on {slug}")
            seen_titles.add(title)
            seen_h1s.add(h1)

            self.assertGreaterEqual(len(desc), 125, f"Meta desc too short on {slug}: {desc}")
            self.assertLessEqual(len(desc), 160, f"Meta desc too long on {slug}: {desc}")
            self.assertGreaterEqual(len(soup.select(".games-grid .game-card")), 24, slug)

            verdict = soup.select_one("section.quick-verdict")
            self.assertIsNotNone(verdict, f"Missing Quick Verdict on {slug}")
            self.assertIn("Quick Verdict:", verdict.get_text(), slug)

            table = soup.select_one("table.picks-table")
            self.assertIsNotNone(table, f"Missing Top Picks comparison table on {slug}")
            self.assertEqual(len(table.select("tbody tr")), 6, slug)

            schemas = [json.loads(s.string) for s in soup.select('script[type="application/ld+json"]')]
            types = {s.get("@type") for s in schemas}
            self.assertTrue({"CollectionPage", "ItemList", "BreadcrumbList", "FAQPage"}.issubset(types), slug)

            md_text = md_path.read_text(encoding="utf-8")
            self.assertIn("## Quick Verdict (TL;DR)", md_text, slug)
            self.assertIn("## Quick Comparison (Top 6 Picks)", md_text, slug)
            self.assertIn(f"https://btwgame.com/best/{slug}", md_text, slug)

    def test_flagship_game_strategy_guides_rendered(self):
        self.assertGreaterEqual(len(FLAGSHIP_GAME_GUIDES), 25)
        for slug in FLAGSHIP_GAME_GUIDES:
            html_path = self.root / "games" / f"{slug}.html"
            self.assertTrue(html_path.is_file(), f"Missing flagship game page {slug}")
            soup = BeautifulSoup(html_path.read_text(encoding="utf-8"), "html.parser")
            guide = soup.select_one("section.flagship-guide")
            self.assertIsNotNone(guide, f"Missing flagship guide on {slug}")
            self.assertEqual(len(guide.select(".features-list li")), 3, slug)
            self.assertGreaterEqual(len(guide.select(".flagship-alt-list a")), 2, slug)

    def test_bidirectional_internal_linking_across_home_categories_and_games(self):
        # 1. Homepage groups all 23 long-tail collections into 3 pillars
        home_soup = BeautifulSoup((self.root / "index.html").read_text(encoding="utf-8"), "html.parser")
        groups = home_soup.select(".matrix-group")
        self.assertEqual(len(groups), len(PILLAR_META))
        home_best_hrefs = {a["href"] for a in home_soup.select(".matrix-groups a")}
        for definition in BEST_PAGE_DEFINITIONS:
            self.assertIn(f"/best/{definition['slug']}", home_best_hrefs)

        # 2. Category pages cross-link to matching long-tail hubs
        cat_expectations = {
            "racing": "/best/drift-car-games-online",
            "driving": "/best/truck-driving-simulator-games",
            "cooking": "/best/papas-cooking-restaurant-games",
            "mahjong-and-card": "/best/free-solitaire-and-mahjong-games",
            "idle-and-clicker": "/best/idle-clicker-tycoon-games",
        }
        for cat_slug, expected_href in cat_expectations.items():
            cat_soup = BeautifulSoup((self.root / "categories" / f"{cat_slug}.html").read_text(encoding="utf-8"), "html.parser")
            hrefs = {a["href"] for a in cat_soup.select(".category-guide a")}
            self.assertIn(expected_href, hrefs, f"/categories/{cat_slug} missing link to {expected_href}")

        # 3. Game detail pages link back UP to specific long-tail hubs
        game_expectations = {
            "capybara-clicker": "/best/idle-clicker-tycoon-games",
            "papas-pizzeria": "/best/papas-cooking-restaurant-games",
            "mahjongg-solitaire": "/best/free-solitaire-and-mahjong-games",
            "ragdoll-archers": "/best/ragdoll-physics-sandbox-games",
        }
        for game_slug, expected_href in game_expectations.items():
            game_path = self.root / "games" / f"{game_slug}.html"
            if not game_path.is_file():
                continue
            game_soup = BeautifulSoup(game_path.read_text(encoding="utf-8"), "html.parser")
            hrefs = {a["href"] for a in game_soup.select(".collection-links-list a")}
            self.assertIn(expected_href, hrefs, f"/games/{game_slug} missing collection link {expected_href}")

    def test_sitemap_llms_and_cloudflare_route_budget(self):
        tree = ET.parse(self.root / "sitemap.xml")
        sitemap_urls = {node.text for node in tree.iter() if node.tag.endswith("}loc")}
        core_tree = ET.parse(self.root / "sitemap-core.xml")
        core_urls = {node.text for node in core_tree.iter() if node.tag.endswith("}loc")}
        llms_txt = (self.root / "llms.txt").read_text(encoding="utf-8")
        llms_full = (self.root / "llms-full.txt").read_text(encoding="utf-8")

        self.assertLessEqual(len(sitemap_urls), 400)
        for definition in BEST_PAGE_DEFINITIONS:
            url = f"https://btwgame.com/best/{definition['slug']}"
            self.assertIn(url, sitemap_urls)
            self.assertIn(url, core_urls)
            self.assertIn(url, llms_txt)
            self.assertIn(url, llms_full)

        routes = json.loads((self.root / "_routes.json").read_text(encoding="utf-8"))
        self.assertLessEqual(len(routes.get("include", [])), 90)
        self.assertIn("/best/*", routes.get("include", []))

    def test_promoted_footer_links_competitor_cleanup_and_thin_noindex(self):
        home_soup = BeautifulSoup((self.root / "index.html").read_text(encoding="utf-8"), "html.parser")
        footer_hrefs = {a["href"] for a in home_soup.select("footer .footer-links a")}
        for slug in (
            "prison-and-room-escape-games",
            "drift-car-games-online",
            "truck-driving-simulator-games",
            "papas-cooking-restaurant-games",
            "free-solitaire-and-mahjong-games",
            "idle-clicker-tycoon-games",
        ):
            self.assertIn(f"/best/{slug}", footer_hrefs)

        for leak_slug in ("pop-stone3", "pregnant-twins-newborn-care", "refrigerator-organizer", "remove-arrow"):
            p = self.root / "games" / f"{leak_slug}.html"
            if p.is_file():
                raw = p.read_text(encoding="utf-8").lower()
                self.assertNotIn("on minigame", raw, leak_slug)
                self.assertNotIn("at minigame", raw, leak_slug)

        exclusions = json.loads(Path("sitemap_excluded_games.json").read_text(encoding="utf-8"))["excluded_games"]
        self.assertGreaterEqual(len(exclusions), 300)
        sample_excluded = next((e["slug"] for e in exclusions if (self.root / "games" / f"{e['slug']}.html").is_file()), None)
        self.assertIsNotNone(sample_excluded)
        excl_soup = BeautifulSoup((self.root / "games" / f"{sample_excluded}.html").read_text(encoding="utf-8"), "html.parser")
        robots = excl_soup.find("meta", attrs={"name": "robots"})
        self.assertIsNotNone(robots, sample_excluded)
        self.assertEqual(robots["content"], "noindex, follow")


if __name__ == "__main__":
    unittest.main()
