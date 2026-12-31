"""Regression tests for Phase 3 GA4 analytics, host guard, and verified source controls."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

from bs4 import BeautifulSoup

from verify_onlinegames_controls import extract_onlinegames_controls


class Phase3AnalyticsTests(unittest.TestCase):
    def test_analytics_js_blocks_non_production_and_tracks_core_events(self):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node.js is required to test analytics.js")
        script = r"""
const assert = require('node:assert/strict');
const { isProductionHost, isAutomatedBrowser, isNoTrackEnabled, createTracker } = require(process.argv[1]);

// 1. Host guard checks
for (const host of ['btwgame.com', 'www.btwgame.com', 'BTWGAME.COM']) {
  assert.equal(isProductionHost(host), true, host);
}
for (const host of ['localhost', '127.0.0.1', '0.0.0.0', 'preview.btwgame.pages.dev', '']) {
  assert.equal(isProductionHost(host), false, host);
}

// 2. Non-production suppresses all events
const localEvents = [];
const localTracker = createTracker({
  hostname: 'localhost',
  send: (name, params) => localEvents.push({ name, params }),
  window: { location: { hostname: 'localhost', pathname: '/games/space-waves' }, addEventListener() {}, setTimeout, clearTimeout },
  document: {
    body: { dataset: { pageType: 'game', gameSlug: 'space-waves', gameTitle: 'Space Waves', gameCategory: 'Arcade', gameSource: 'crazygames' } },
    addEventListener() {},
    getElementById() { return null; },
    querySelectorAll() { return []; },
  },
});
localTracker.init();
assert.equal(localTracker.markPlayStart('play_now_button'), false);
assert.equal(localTracker.trackSearch('puzzle', 'catalog_filter', 10), false);
assert.equal(localEvents.length, 0);

// 2b. Automated / headless browsers and ?notrack=1 opt-out suppress all events even on btwgame.com
assert.equal(isAutomatedBrowser({ navigator: { webdriver: true, userAgent: 'Mozilla/5.0 Chrome/131.0' } }), true);
assert.equal(isAutomatedBrowser({ navigator: { webdriver: false, userAgent: 'Mozilla/5.0 HeadlessChrome/131.0' } }), true);
assert.equal(isAutomatedBrowser({ navigator: { webdriver: false, userAgent: 'Mozilla/5.0 Chrome/131.0 Safari/537.36' } }), false);
assert.equal(isNoTrackEnabled({ location: { search: '?notrack=1' } }), true);
assert.equal(isNoTrackEnabled({ location: { search: '?foo=bar' } }), false);

const botEvents = [];
const botTracker = createTracker({
  hostname: 'btwgame.com',
  send: (name, params) => botEvents.push({ name, params }),
  window: {
    location: { hostname: 'btwgame.com', pathname: '/games/space-waves', search: '' },
    navigator: { webdriver: true, userAgent: 'Mozilla/5.0 HeadlessChrome/131.0' },
    addEventListener() {},
    setTimeout,
    clearTimeout,
  },
  document: {
    body: { dataset: { pageType: 'game', gameSlug: 'space-waves', gameTitle: 'Space Waves', gameCategory: 'Arcade', gameSource: 'crazygames' } },
    addEventListener() {},
    getElementById() { return null; },
    querySelectorAll() { return []; },
  },
});
assert.equal(botTracker.enabled, false);
botTracker.init();
assert.equal(botTracker.markPlayStart('play_now_button'), false);
assert.equal(botEvents.length, 0);

const optOutEvents = [];
const optOutTracker = createTracker({
  hostname: 'btwgame.com',
  send: (name, params) => optOutEvents.push({ name, params }),
  window: {
    location: { hostname: 'btwgame.com', pathname: '/games/space-waves', search: '?notrack=1' },
    navigator: { webdriver: false, userAgent: 'Mozilla/5.0 Chrome/131.0' },
    addEventListener() {},
    setTimeout,
    clearTimeout,
  },
  document: {
    body: { dataset: { pageType: 'game', gameSlug: 'space-waves', gameTitle: 'Space Waves', gameCategory: 'Arcade', gameSource: 'crazygames' } },
    addEventListener() {},
    getElementById() { return null; },
    querySelectorAll() { return []; },
  },
});
assert.equal(optOutTracker.enabled, false);
optOutTracker.init();
assert.equal(optOutEvents.length, 0);

// 3. Production fires core events with deduplication
const prodEvents = [];
const listeners = {};
let fullscreenCalled = false;
let scheduledFn = null;
let intervalFn = null;
let intervalCleared = false;

function makeNode(spec = {}) {
  return {
    id: spec.id || '',
    open: Boolean(spec.open),
    textContent: spec.textContent || '',
    getAttribute(attr) { return (spec.attrs || {})[attr] || null; },
    closest(selector) {
      return (spec.matches && spec.matches[selector]) || null;
    },
    querySelector(sel) {
      return (spec.children && spec.children[sel]) || null;
    },
    addEventListener(type, fn) {
      listeners[`${spec.id || spec.key || 'node'}:${type}`] = fn;
    },
    requestFullscreen() { fullscreenCalled = true; },
  };
}

const iframe = makeNode({ id: 'gameIframe' });
const fsBtn = makeNode({ id: 'fullscreenBtn' });
const faqDetails = makeNode({
  key: 'faq',
  open: true,
  children: { summary: { textContent: 'How do I play Space Waves?' } },
});

const prodDoc = {
  hidden: false,
  activeElement: iframe,
  body: { dataset: { pageType: 'game', gameSlug: 'space-waves', gameTitle: 'Space Waves', gameCategory: 'Arcade', gameSource: 'crazygames' } },
  addEventListener(type, fn) { listeners[`doc:${type}`] = fn; },
  getElementById(id) {
    if (id === 'gameIframe') return iframe;
    if (id === 'fullscreenBtn') return fsBtn;
    return null;
  },
  querySelectorAll(sel) {
    return sel === 'details.faq-item' ? [faqDetails] : [];
  },
};

const prodWin = {
  location: { hostname: 'btwgame.com', pathname: '/games/space-waves' },
  addEventListener(type, fn) { listeners[`win:${type}`] = fn; },
  setTimeout(fn) { scheduledFn = fn; return 1; },
  clearTimeout() {},
  setInterval(fn) { intervalFn = fn; return 2; },
  clearInterval() { intervalCleared = true; },
};

const prodTracker = createTracker({
  hostname: 'btwgame.com',
  window: prodWin,
  document: prodDoc,
  engagedDelayMs: 30000,
  send: (name, params) => prodEvents.push({ name, params }),
});

prodTracker.init();
assert.equal(prodEvents.length, 1);
assert.equal(prodEvents[0].name, 'game_view');
assert.equal(prodEvents[0].params.game_slug, 'space-waves');

// Click fullscreen -> triggers fullscreen + game_play_start once
listeners['fullscreenBtn:click']();
assert.equal(fullscreenCalled, true);
assert.deepEqual(prodEvents.map(e => e.name), ['game_view', 'game_play_start', 'game_fullscreen']);

// Blur into iframe after already started -> should NOT duplicate game_play_start
listeners['win:blur']();
assert.equal(prodEvents.filter(e => e.name === 'game_play_start').length, 1);

// 30s engaged timer fires once
assert.equal(typeof scheduledFn, 'function');
scheduledFn();
assert.equal(prodEvents.at(-1).name, 'game_play_engaged');
assert.equal(prodEvents.at(-1).params.engaged_seconds, 30);

// Delegated clicks: category, best guide, related game, load more, external source
const categoryAnchor = makeNode({ attrs: { href: '/categories/puzzle' } });
categoryAnchor.closest = (s) => (s === 'a[href]' ? categoryAnchor : s === '.side-rail' ? {} : null);
listeners['doc:click']({ target: categoryAnchor });
assert.equal(prodEvents.at(-1).name, 'category_click');
assert.equal(prodEvents.at(-1).params.category_slug, 'puzzle');
assert.equal(prodEvents.at(-1).params.source_section, 'side_rail');

const bestAnchor = makeNode({ attrs: { href: '/best/unblocked-games' } });
bestAnchor.closest = (s) => (s === 'a[href]' ? bestAnchor : s === 'header' ? {} : null);
listeners['doc:click']({ target: bestAnchor });
assert.equal(prodEvents.at(-1).name, 'best_guide_click');
assert.equal(prodEvents.at(-1).params.guide_slug, 'unblocked-games');

const relatedAnchor = makeNode({ attrs: { href: '/games/2048' } });
relatedAnchor.closest = (s) => (s === 'a[href]' ? relatedAnchor : s === '.play-next-panel' ? {} : null);
listeners['doc:click']({ target: relatedAnchor });
assert.equal(prodEvents.at(-1).name, 'related_game_click');
assert.equal(prodEvents.at(-1).params.target_slug, '2048');
assert.equal(prodEvents.at(-1).params.source_section, 'play_next');

const loadMoreBtn = makeNode({ id: 'loadMoreBtn' });
loadMoreBtn.closest = (s) => (s === '#loadMoreBtn, #categoryLoadMoreBtn' ? loadMoreBtn : null);
listeners['doc:click']({ target: loadMoreBtn });
assert.equal(prodEvents.at(-1).name, 'catalog_load_more');

// Search validation & dedupe
assert.equal(prodTracker.trackSearch('a', 'header_nav'), false);
assert.equal(prodTracker.trackSearch('  Puzzle ', 'header_nav', 42), true);
assert.equal(prodTracker.trackSearch('puzzle', 'header_nav', 42), false);
assert.equal(prodEvents.at(-1).name, 'site_search');
assert.equal(prodEvents.at(-1).params.search_term, 'puzzle');

// FAQ toggle fires once per question
listeners['faq:toggle']();
listeners['faq:toggle']();
assert.equal(prodEvents.filter(e => e.name === 'faq_toggle').length, 1);

// Visible heartbeat fires at 15s, 45s, 120s, 300s and pauses when hidden
assert.equal(typeof intervalFn, 'function');
prodDoc.hidden = true;
for (let i = 0; i < 30; i++) intervalFn();
assert.equal(prodEvents.filter(e => e.name === 'game_play_heartbeat').length, 0);

prodDoc.hidden = false;
for (let i = 0; i < 15; i++) intervalFn();
assert.deepEqual(
  prodEvents.filter(e => e.name === 'game_play_heartbeat').map(e => e.params.elapsed_seconds),
  [15]
);
assert.deepEqual(
  prodEvents.filter(e => e.name === 'game_play_heartbeat').map(e => e.params.engagement_time_msec),
  [15000]
);
for (let i = 0; i < 285; i++) intervalFn();
const heartbeats = prodEvents.filter(e => e.name === 'game_play_heartbeat');
assert.deepEqual(heartbeats.map(e => e.params.elapsed_seconds), [15, 45, 120, 300]);
assert.deepEqual(heartbeats.map(e => e.params.engagement_time_msec), [15000, 30000, 75000, 180000]);
assert.equal(intervalCleared, true);

// Mid-interval pagehide flushes remainder engagement_time_msec once via beacon
const flushEvents = [];
const flushListeners = {};
let flushTick = null;
const flushTracker = createTracker({
  hostname: 'btwgame.com',
  window: {
    location: { hostname: 'btwgame.com', pathname: '/games/space-waves' },
    addEventListener(type, fn) { flushListeners[type] = fn; },
    setTimeout() { return 1; },
    clearTimeout() {},
    setInterval(fn) { flushTick = fn; return 2; },
    clearInterval() {},
  },
  document: {
    hidden: false,
    body: { dataset: { pageType: 'game', gameSlug: 'space-waves', gameTitle: 'Space Waves', gameCategory: 'Arcade', gameSource: 'crazygames' } },
    addEventListener() {},
    getElementById() { return null; },
    querySelectorAll() { return []; },
  },
  send: (name, params) => flushEvents.push({ name, params }),
});
flushTracker.init();
for (let i = 0; i < 27; i++) flushTick();
flushListeners['pagehide']();
flushListeners['pagehide']();
const flushed = flushEvents.filter(e => e.name === 'game_play_heartbeat');
assert.deepEqual(flushed.map(e => e.params.elapsed_seconds), [15, 27]);
assert.deepEqual(flushed.map(e => e.params.engagement_time_msec), [15000, 12000]);
assert.equal(flushed[1].params.transport_type, 'beacon');
"""
        subprocess.run([node, "-e", script, str(Path("static/assets/js/analytics.js").resolve())], check=True)

    def test_published_pages_use_host_guarded_ga_and_analytics_script(self):
        root = Path("static_html")
        self.assertEqual(
            Path("static/assets/js/analytics.js").read_text(encoding="utf-8"),
            (root / "assets/js/analytics.js").read_text(encoding="utf-8"),
        )
        for rel in (
            "index.html",
            "games.html",
            "about.html",
            "best/unblocked-games.html",
            "categories/puzzle.html",
            "games/space-waves.html",
        ):
            raw = (root / rel).read_text(encoding="utf-8")
            self.assertIn("ga-disable-G-SM7PBYVK97", raw, rel)
            self.assertIn("nav.webdriver === true", raw, rel)
            self.assertIn("HeadlessChrome", raw, rel)
            self.assertIn('/assets/js/analytics.js', raw, rel)
            self.assertNotIn("gtag('event', 'game_view'", raw, rel)

        game_soup = BeautifulSoup((root / "games/space-waves.html").read_text(encoding="utf-8"), "html.parser")
        self.assertEqual(game_soup.body["data-page-type"], "game")
        self.assertEqual(game_soup.body["data-game-slug"], "space-waves")
        self.assertIsNotNone(game_soup.find(id="fullscreenBtn"))

    def test_onlinegames_controls_extractor_and_verified_backfill(self):
        table_html = """
        <h2>Controls</h2>
        <table>
          <tr><th>Action</th><th>Control</th></tr>
          <tr><td>Steer</td><td>WASD or Arrow Keys</td></tr>
          <tr><td>Brake</td><td>Spacebar</td></tr>
        </table>
        """
        self.assertEqual(
            extract_onlinegames_controls(table_html),
            {"Steer": "WASD or Arrow Keys", "Brake": "Spacebar"},
        )
        list_html = """
        <h3>Controls</h3>
        <ul>
          <li>WASD: Move\u00c2\u00a0</li>
          <li>Left Click: Shoot</li>
        </ul>
        """
        self.assertEqual(
            extract_onlinegames_controls(list_html),
            {"WASD": "Move", "Left Click": "Shoot"},
        )

        # Verify at least 250 onlinegames.io games gained verified controls in static_html with zero mojibake
        fact_checks = json.loads(Path("catalog_fact_checks.json").read_text(encoding="utf-8"))["games"]
        confirmed_og = [
            slug for slug, entry in fact_checks.items()
            if "onlinegames.io" in (entry.get("source_url") or "") and entry.get("controls")
        ]
        self.assertGreaterEqual(len(confirmed_og), 250)
        for slug in confirmed_og:
            self.assertNotIn("Â", json.dumps(fact_checks[slug], ensure_ascii=False), slug)
        sample_slug = confirmed_og[0]
        sample_html = (Path("static_html/games") / f"{sample_slug}.html").read_text(encoding="utf-8")
        self.assertIn('<h3 class="card-title">Controls</h3>', sample_html)

    def test_unique_descriptions_released_and_boilerplate_faq_trimmed(self):
        for slug, expected_phrase in (
            ("monster-survivors", "monster waves"),
            ("papas-donuteria", "donuts"),
            ("kill-io", "arena"),
        ):
            soup = BeautifulSoup((Path("static_html/games") / f"{slug}.html").read_text(encoding="utf-8"), "html.parser")
            meta_desc = soup.find("meta", attrs={"name": "description"})["content"]
            self.assertNotIn("Check the controls below and open the embedded player", meta_desc, slug)
            self.assertIn(expected_phrase, soup.get_text().lower(), slug)
            faq_questions = [s.get_text(strip=True) for s in soup.select(".faq-item summary")]
            self.assertTrue(any(q.startswith("What is ") for q in faq_questions), slug)
            self.assertFalse(any(q.startswith("Is BTW game the official publisher") for q in faq_questions), slug)
            self.assertFalse(any(q.startswith("What kind of game is ") for q in faq_questions), slug)

        # Competitor template phrase should not leak into game meta description or FAQ
        hehe_soup = BeautifulSoup(Path("static_html/games/hehe-forest-house.html").read_text(encoding="utf-8"), "html.parser")
        self.assertNotIn("at minigame", hehe_soup.find("meta", attrs={"name": "description"})["content"].lower())
        self.assertIn("forest house", hehe_soup.get_text().lower())

        # Sitemap should exclude needs_review & thin listings
        exclusions = json.loads(Path("sitemap_excluded_games.json").read_text(encoding="utf-8"))["excluded_games"]
        self.assertGreaterEqual(len(exclusions), 45)
        sitemap_text = Path("static_html/sitemap.xml").read_text(encoding="utf-8")
        for entry in exclusions[:20]:
            self.assertNotIn(f"/games/{entry['slug']}</loc>", sitemap_text)


if __name__ == "__main__":
    unittest.main()
