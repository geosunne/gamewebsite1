#!/usr/bin/env python3
"""Verify and backfill real source controls for top onlinegames.io titles."""
import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from catalog_quality import clean_source_text

FACT_CHECKS_PATH = Path("catalog_fact_checks.json")
CATALOG_PATH = Path("static_html/all_games.json")
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def clean_control_text(value):
    text = str(value or "").replace("\u00c2\u00a0", " ").replace("\xa0", " ")
    return clean_source_text(text)


def extract_onlinegames_controls(html):
    """Extract verified controls from an onlinegames.io page without inventing facts."""
    soup = BeautifulSoup(html, "html.parser")
    for heading in soup.find_all(["h2", "h3", "h4"]):
        if "control" not in heading.get_text(" ", strip=True).lower():
            continue
        controls = {}
        notes = []
        for sibling in heading.find_next_siblings():
            if sibling.name in ("h2", "h3", "h4"):
                break
            if sibling.name == "table":
                header_cols = []
                for row in sibling.find_all("tr"):
                    cells = [clean_control_text(cell.get_text(" ")) for cell in row.find_all(["th", "td"])]
                    if len(cells) < 2:
                        continue
                    action = cells[0]
                    if not action:
                        continue
                    is_header = (
                        bool(row.find("th"))
                        or action.lower() in {"action", "control", "controls", "key", "keys", "command"}
                    )
                    if is_header and not header_cols:
                        header_cols = cells
                        continue
                    if len(cells) >= 3 and len(header_cols) >= 3:
                        parts = [
                            f"{header_cols[i]}: {cells[i]}"
                            for i in range(1, min(len(cells), len(header_cols)))
                            if cells[i]
                        ]
                        key = " / ".join(parts)
                    else:
                        key = cells[1]
                    if not key:
                        continue
                    controls[action[:80]] = key[:180]
            elif sibling.name in ("ul", "ol"):
                for item in sibling.find_all("li", recursive=False):
                    text = clean_control_text(item.get_text(" "))
                    if not text:
                        continue
                    if ":" in text:
                        left, right = text.split(":", 1)
                        left = clean_control_text(left)
                        right = clean_control_text(right)
                        if left and right and len(left) <= 60:
                            controls[left] = right[:180]
                            continue
                    notes.append(text)
            elif sibling.name == "p":
                text = clean_control_text(sibling.get_text(" "))
                if text:
                    notes.append(text)
        if controls:
            return controls
        if notes:
            joined = " ".join(notes)
            if len(joined) >= 12:
                return {"Controls": joined[:500]}
    return {}


def fetch_controls_for_game(game, timeout=12):
    url = game.get("game_url") or ""
    if "onlinegames.io" not in url:
        return game["slug"], None, "non_onlinegames"
    try:
        response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
        if response.status_code != 200:
            return game["slug"], None, f"http_{response.status_code}"
        response.encoding = "utf-8"
        controls = extract_onlinegames_controls(response.text)
        if not controls:
            return game["slug"], None, "no_controls_section"
        return game["slug"], {
            "source_url": url,
            "source_check_status": "confirmed",
            "source_check_attempted_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source_checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "controls": controls,
        }, "confirmed"
    except Exception as exc:
        return game["slug"], None, f"error:{type(exc).__name__}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=50, help="Maximum top missing-controls games to probe")
    parser.add_argument("--workers", type=int, default=8, help="Concurrent HTTP workers")
    parser.add_argument("--dry-run", action="store_true", help="Report findings without writing catalog_fact_checks.json")
    args = parser.parse_args()

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))["games"]
    fact_checks = json.loads(FACT_CHECKS_PATH.read_text(encoding="utf-8")) if FACT_CHECKS_PATH.exists() else {"schema_version": 1, "games": {}}
    existing = fact_checks.setdefault("games", {})

    candidates = [
        game for game in catalog
        if not game.get("controls")
        and "onlinegames.io" in (game.get("game_url") or "")
        and not existing.get(game["slug"], {}).get("controls")
    ]
    candidates.sort(key=lambda g: (g.get("total_plays") or 0), reverse=True)
    batch = candidates[: args.limit]
    print(f"Probing {len(batch)} top onlinegames.io games missing controls (out of {len(candidates)} candidates)...")

    confirmed = {}
    statuses = {}
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(fetch_controls_for_game, game) for game in batch]
        for future in as_completed(futures):
            slug, record, status = future.result()
            statuses[status] = statuses.get(status, 0) + 1
            if record:
                confirmed[slug] = record

    print(f"Results: {statuses}")
    print(f"Confirmed real controls: {len(confirmed)}")

    if not args.dry_run and confirmed:
        for slug, record in sorted(confirmed.items()):
            prev = existing.get(slug, {})
            merged = dict(prev)
            merged.update(record)
            existing[slug] = merged
        FACT_CHECKS_PATH.write_text(json.dumps(fact_checks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Updated {FACT_CHECKS_PATH} (total fact-checked games: {len(existing)})")


if __name__ == "__main__":
    main()
