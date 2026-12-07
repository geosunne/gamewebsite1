#!/usr/bin/env python3
"""
Generate static HTML pages for all games and update all_games.json
"""
import requests
import argparse
import json
import os
import shutil
import time
import re
import hashlib
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor, as_completed
from html import escape as html_escape
from urllib.parse import quote, urlparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
from catalog_quality import clean_source_text, normalize_source_metrics, catalog_popularity, source_rating, has_blocked_embed, apply_catalog_provenance, catalog_datetime, merge_catalog_record
from site_content_dates import seed_content_dates
from site_icons import (
    BRAND_MARK,
    SOCIAL_IMAGE,
    SOCIAL_IMAGE_ALT,
    copy_root_favicon,
    render_discovery_links,
    render_site_icons,
    render_social_meta,
    write_site_manifest,
)
from site_retirements import write_retired_game_routes

with Path(__file__).with_name("game_content_overrides.json").open(encoding="utf-8") as guide_file:
    GAME_GUIDES = json.load(guide_file)
FACT_CHECKS_PATH = Path(__file__).with_name("catalog_fact_checks.json")
FACT_CHECKS = json.loads(FACT_CHECKS_PATH.read_text()).get("games", {}) if FACT_CHECKS_PATH.exists() else {}

BASE_URL = "http://localhost:8000"
SITE_URL = "https://btwgame.com"
SITE_NAME = "BTW game"
SITE_IMAGE = f"{SITE_URL}/assets/icons/favicon-512x512.png"
INITIAL_CATALOG_CARD_COUNT = 60
CATALOG_PAGE_SIZE = 60
CATEGORY_INITIAL_CARD_COUNT = 96
THUMBNAIL_CACHE_DIR = "static/assets/thumbnails"
THUMBNAIL_WIDTH = 320
THUMBNAIL_HEIGHT = 200
THUMBNAIL_VERSION = "cover-16x10-v2"
THUMBNAIL_QUALITY = 82
THUMBNAIL_TIMEOUT = 5
THUMBNAIL_WORKERS = 16

MOJIBAKE_REPLACEMENTS = {
    "Â\xa0": " ",
    "\xa0": " ",
    "Â": "",
    "â": "'",
    "â€™": "'",
    "â": "'",
    "â€˜": "'",
    "â": '"',
    "â€œ": '"',
    "â": '"',
    "â€": '"',
    "â": "-",
    "â€”": "-",
    "â": "-",
    "â€“": "-",
    "â": "-",
    "â€‘": "-",
    "â¦": "...",
    "â€¦": "...",
    "â¢": "-",
    "â€¢": "-",
    "â¼": "",
    "â\x80\x8b": "",
    "\u200b": "",
}

CATEGORY_GUIDES = {
    "Action": {
        "title": "Free action games",
        "intro": "Action games on BTW game focus on quick decisions, movement, timing, and short bursts of pressure. Open a game, learn the controls, and jump into a fast browser session.",
        "sections": [
            ("Fast movement games", "Choose action games when you want dodging, jumping, chasing, combat, or quick restarts."),
            ("Good next categories", "Parkour adds more jumping skill, Shooter adds aiming, and Strategy adds planning to the pressure."),
        ],
        "faq": [
            ("What are action games?", "Action games are browser games built around timing, movement, reactions, and active play."),
            ("Are action games free on BTW game?", "Yes. Action games in this catalog can be played free in the browser without downloads."),
        ],
    },
    "Adventure": {
        "title": "Free adventure games",
        "intro": "Adventure games are about exploring, escaping, solving problems, and discovering what happens next. They fit casual players who want a quick journey with browser-friendly controls.",
        "sections": [
            ("Escape and story games", "Many adventure games give you a situation to read, a route to find, or a small story beat to finish."),
            ("Explore more", "Try Parkour for movement challenges, Puzzle for calmer problem solving, or Simulation for slower exploration."),
        ],
        "faq": [
            ("What makes a game an adventure game?", "Adventure games usually give you a place to explore, a problem to solve, or a journey that moves forward."),
            ("Can adventure games be played quickly?", "Yes. Many adventure games on BTW game are suited to short browser sessions."),
        ],
    },
    "Racing": {
        "title": "Free racing games",
        "intro": "Racing games are built for speed, clean turns, stunts, traffic runs, and quick restarts. Pick a car, bike, or vehicle game and play instantly.",
        "sections": [
            ("Drift and stunt games", "Drift games reward control, while stunt games add ramps, loops, and open spaces."),
            ("Vehicle variety", "The racing shelf can include cars, bikes, traffic driving, boat races, and broader driving simulators."),
        ],
        "faq": [
            ("Are racing games only about cars?", "Mostly, but this category also includes bikes, stunt vehicles, traffic games, and simulators."),
            ("Do racing games need downloads?", "No. BTW game racing games are browser games and open from the game page."),
        ],
    },
    "Puzzle": {
        "title": "Free puzzle games",
        "intro": "Puzzle games give you a slower browser break: match pieces, solve patterns, plan moves, and look for the cleanest answer.",
        "sections": [
            ("Logic and pattern games", "Puzzle games reward attention and planning more than fast clicks."),
            ("Short-session play", "Many puzzle games work well for one board, one level, or one quick attempt."),
        ],
        "faq": [
            ("What are good puzzle games for a short break?", "Try games with clear rules, simple boards, and quick restarts."),
            ("Are puzzle games free on BTW game?", "Yes. The puzzle games listed here are free browser games."),
        ],
    },
    "Sports": {
        "title": "Free sports games",
        "intro": "Sports games turn familiar rules into quick browser matches, shots, races, and arcade-style competitions.",
        "sections": [
            ("Quick matches", "Many sports games are built around compact rounds, penalty shots, hoops, or short attempts."),
            ("Competitive feel", "Try Racing for speed, Action for pressure, or Casual for lower-stress play."),
        ],
        "faq": [
            ("What sports games can I play online?", "BTW game includes soccer, basketball, tennis, golf, and arcade sports games."),
            ("Are sports games quick to start?", "Yes. Most sports games here are designed for instant browser play."),
        ],
    },
    "Strategy": {
        "title": "Free strategy games",
        "intro": "Strategy games ask you to plan, react, defend, build, or choose the next move. They are useful when you want more thinking in a browser game.",
        "sections": [
            ("Planning games", "Tower defense, battle, board, and management games all reward better decisions over time."),
            ("Nearby categories", "Puzzle is calmer, Simulation adds systems, and Action keeps the pace higher."),
        ],
        "faq": [
            ("Are strategy games hard for beginners?", "Some are deeper, but many teach through short rounds and visible feedback."),
            ("Can I play strategy games without an account?", "Browsing BTW game does not require an account. Individual games may require their own account, so check each listing."),
        ],
    },
    "Simulation": {
        "title": "Free simulation games",
        "intro": "Simulation games let you try a role, vehicle, job, or small world. They are good when you want control and discovery instead of constant pressure.",
        "sections": [
            ("Role and job games", "Try a task, learn the loop, and improve over time with familiar goals."),
            ("World and vehicle simulators", "Explore, test controls, and create your own small goals."),
        ],
        "faq": [
            ("Are simulation games relaxing?", "Many are, though some include action or timed challenges."),
            ("What categories are similar?", "Racing, Adventure, and Strategy are strong next shelves."),
        ],
    },
    "Casual": {
        "title": "Free casual games",
        "intro": "Casual games are simple to open, easy to understand, and good for short breaks at home, school, or between tasks.",
        "sections": [
            ("Quick break games", "These games get to the point quickly with simple rules and visible goals."),
            ("Light challenge", "Casual does not always mean easy; it means the game is easy to enter and retry."),
        ],
        "faq": [
            ("What is a casual game?", "A casual game is easy to start, simple to understand, and suited to shorter play sessions."),
            ("Are casual games good for students?", "Many are short and browser-friendly, but players should choose games that fit their setting and rules."),
        ],
    },
    "Clicker": {
        "title": "Free clicker games",
        "intro": "Clicker games turn small actions into visible progress. Click, upgrade, unlock, and watch the numbers or tools grow.",
        "sections": [
            ("Upgrade loops", "Most clicker games are about choosing what to improve next."),
            ("Idle-friendly play", "Some clicker games are easy to check between other activities."),
        ],
        "faq": [
            ("What is a clicker game?", "A clicker game uses repeated taps or clicks to earn progress and unlock upgrades."),
            ("What is similar to clicker games?", "Casual, Simulation, and Strategy games often have related progress loops."),
        ],
    },
    "Cooking": {
        "title": "Free cooking games",
        "intro": "Cooking games are about timing, orders, recipes, and serving customers. They are playful routine games with clear goals and quick feedback.",
        "sections": [
            ("Restaurant routines", "Take orders, prepare food, and keep the line moving."),
            ("Low-pressure progress", "Cooking games are easy to understand and often reward steady improvement."),
        ],
        "faq": [
            ("Are cooking games good for kids?", "Many use clear routines and friendly goals, but families should still choose age-appropriate games."),
            ("What categories are similar?", "Casual, Simulation, and Puzzle are close fits."),
        ],
    },
    "Parkour": {
        "title": "Free parkour games",
        "intro": "Parkour games focus on jumps, timing, routes, obstacles, and retries. They are ideal when you want movement skill without a long tutorial.",
        "sections": [
            ("Obby and obstacle games", "Fail, restart, and improve the route through visible platforms and hazards."),
            ("Speed and rhythm", "Some parkour games feel closer to runner or rhythm games where timing matters most."),
        ],
        "faq": [
            ("Are parkour games hard?", "They can be, but quick restarts make them easy to practice."),
            ("What categories are close to parkour?", "Action, Adventure, and Casual all overlap with parkour games."),
        ],
    },
    "Shooter": {
        "title": "Free shooter games",
        "intro": "Shooter games focus on aim, awareness, and fast reactions. The best first picks have clear controls and quick rounds.",
        "sections": [
            ("Arena and battle games", "Arena shooters reward positioning, awareness, and quick decisions."),
            ("Target games", "Sniper and target games slow the pace and focus on accuracy."),
        ],
        "faq": [
            ("Are shooter games suitable for every player?", "No. Some include combat themes, so younger players should choose with adult guidance."),
            ("What categories are close to shooter games?", "Action, Strategy, and io Games are nearby categories."),
        ],
    },
    "io Games": {
        "title": "Free io games",
        "intro": "Io games are quick competitive browser games with simple rules and fast restarts. They work well for short sessions and easy sharing.",
        "sections": [
            ("Fast competitive rounds", "Move, collect, survive, claim space, or compete with simple controls."),
            ("Quick retries", "The restart loop is short, so these games are easy to sample."),
        ],
        "faq": [
            ("What does io games mean?", "On BTW game it means fast browser games with simple rules, quick rounds, and competitive energy."),
            ("What categories are close to io games?", "Action, Shooter, and Casual are close fits."),
        ],
    },
}

CATEGORY_ORDER = [
    "Action", "Adventure", "Arcade", "Puzzle", "Match & Merge", "Mahjong & Card",
    "Word & Trivia", "Racing", "Driving", "Parking", "Sports", "Soccer",
    "Basketball", "Shooter", "Sniper", "Horror", "Survival", "Parkour",
    "Obby", "Platformer", "Runner", "Simulation", "Management",
    "Idle & Clicker", "Cooking", "Dress Up", "Beauty", "Two Player",
    "Multiplayer", "io Games", "Strategy", "Tower Defense", "Clicker", "Casual"
]

RAIL_CATEGORIES = ["Action", "Puzzle", "Racing", "Shooter", "Parkour", "Sports"]
MIN_PRIMARY_CATEGORY_GAMES = 10
THIN_CATEGORY_FALLBACKS = {
    "Arcade": "Casual",
    "Parking": "Driving",
    "Multiplayer": "io Games",
}
HOME_CATEGORY_LIMIT = 10
GEO_STATIC_PAGES = [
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

BEST_PAGE_DEFINITIONS = [
    {
        "slug": "free-online-games",
        "title": "Best free online games",
        "description": "Play top free online browser games on BTW game with instant HTML5 loading, verified controls, category guides, and zero downloads required.",
        "h1": "Best free online games",
        "intro": "This list highlights free browser games that are easy to open, quick to understand, and useful when you want a short play session.",
        "selectors": {
            "categories": ["Action", "Puzzle", "Racing", "Casual", "Sports"],
        },
        "sections": [
            ("What makes these games good picks?", "They are chosen for fast loading, clear controls, replay value, and broad appeal across casual players."),
            ("How to choose", "Start with action for energy, puzzle for slower thinking, racing for speed, and casual games for lighter breaks."),
        ],
        "faq": [
            ("Are these online games free?", "Yes. BTW game focuses on free browser games that can be opened without a download."),
            ("Do I need an account?", "You can browse BTW game without an account. Individual game providers may require an account to play."),
        ],
    },
    {
        "slug": "unblocked-games",
        "title": "Best Unblocked Browser Games",
        "description": "Play free HTML5 unblocked browser games on desktop and Chromebook at BTW game with no downloads, clear controls, and fast-loading quick breaks.",
        "h1": "Best unblocked browser games",
        "intro": "These HTML5 browser games open directly in modern desktop and Chromebook browsers without installing plugins or launchers from BTW game. Always follow your school, library, or workplace rules.",
        "selectors": {
            "categories": ["Puzzle", "Casual", "Arcade", "Runner", "Word & Trivia", "Sports"],
        },
        "sections": [
            ("Built for standard web browsers", "Every pick on this page runs through standard HTML5 browser embeds rather than Flash or desktop installers, making them practical for quick breaks on laptops and Chromebooks."),
            ("Easy to pause and resume", "Puzzle, word, arcade, and casual titles let you jump in for a few minutes and step away cleanly when break time ends."),
        ],
        "faq": [
            ("Do these browser games require downloads or plugins?", "No. BTW game lists HTML5 browser games that open directly inside modern web browsers without installing software from our site."),
            ("Can I play these games on a Chromebook?", "Most picks work on desktop and Chromebook browsers, though individual game compatibility and local network policies depend on the provider and your device settings."),
            ("Do I need an account to browse BTW game?", "No account is needed to browse BTW game. Individual third-party game providers may offer optional or required accounts."),
        ],
    },
    {
        "slug": "browser-games-for-school",
        "title": "Best browser games for school breaks",
        "description": "Discover quick browser games for school breaks on BTW game, featuring puzzle, trivia, and casual picks with simple controls and short rounds.",
        "h1": "Best browser games for school breaks",
        "intro": "These games are selected for quick sessions, simple rules, and browser-friendly play. Always follow your school or family rules about when games are allowed.",
        "selectors": {
            "categories": ["Puzzle", "Casual", "Word & Trivia", "Sports", "Cooking"],
        },
        "sections": [
            ("Short-session games", "Pick games with clear rounds, quick restarts, and simple goals when time is limited."),
            ("Lower-pressure choices", "Puzzle, word, cooking, and casual games are often calmer than shooter or horror games."),
        ],
        "faq": [
            ("Are these games school appropriate?", "They are lighter browser-game picks, but players should follow school rules and choose age-appropriate games."),
            ("Can I play without downloading?", "Yes. These picks are browser games and do not require installing an app from BTW game."),
        ],
    },
    {
        "slug": "quick-games",
        "title": "Best quick games",
        "description": "Play fast-loading quick browser games on BTW game built for short breaks, instant restarts, clear controls, and compact rounds with no downloads.",
        "h1": "Best quick games",
        "intro": "Quick games are useful when you want a fast start, a compact round, and a clean stop after a short break.",
        "selectors": {
            "categories": ["Runner", "Parkour", "Action", "Arcade", "Puzzle"],
        },
        "sections": [
            ("Fast starts", "Look for games with one-screen rules, obvious goals, and immediate feedback."),
            ("Easy stopping points", "Runner, parkour, arcade, and puzzle games often work well because each attempt or level is compact."),
        ],
        "faq": [
            ("What counts as a quick game?", "A quick game starts fast, teaches quickly, and works in short browser sessions."),
            ("Which quick game category should I try first?", "Try Runner or Parkour for movement, Puzzle for calmer play, and Action for faster reactions."),
        ],
    },
    {
        "slug": "mobile-browser-games",
        "title": "Best mobile browser games",
        "description": "Explore mobile-friendly HTML5 browser games on BTW game with touch-ready controls across phones, tablets, and desktop browsers—no app needed.",
        "h1": "Best mobile browser games",
        "intro": "These picks favor simple interactions, clear screens, and game styles that can work well across phones, tablets, and desktop browsers.",
        "selectors": {
            "categories": ["Casual", "Puzzle", "Match & Merge", "Cooking", "Idle & Clicker"],
        },
        "sections": [
            ("Touch-friendly play", "Casual, puzzle, match, cooking, and clicker games often use simple taps, drags, or single-action controls."),
            ("Cross-device browsing", "Open a game page directly in the browser and check the in-game prompts for device-specific controls."),
        ],
        "faq": [
            ("Do all games work on mobile?", "Not every game is ideal on every device. Check the game page and in-game prompts for controls."),
            ("Do I need to install an app?", "No. BTW game links to browser games that open from the page."),
        ],
    },
    {
        "slug": "no-download-games",
        "title": "Best no-download games",
        "description": "Play free no-download browser games directly on BTW game with instant HTML5 access across action, puzzle, racing, and sports—no installer needed.",
        "h1": "Best no-download games",
        "intro": "No-download games are browser games you can open from the page without installing a separate app or launcher from BTW game.",
        "selectors": {
            "categories": ["Action", "Puzzle", "Racing", "Sports", "Simulation"],
        },
        "sections": [
            ("Why no-download games are useful", "They reduce setup time and make it easier to try several games before choosing one to keep playing."),
            ("Good first picks", "Start with familiar categories like puzzle, racing, sports, or action if you want predictable controls."),
        ],
        "faq": [
            ("What is a no-download game?", "A no-download game opens in the browser without installing a separate app from BTW game."),
            ("Are no-download games free?", "The games listed on BTW game are presented as free browser games."),
        ],
    },
    {
        "slug": "two-player-games",
        "title": "Best Two-Player Browser Games",
        "description": "Play free two-player and local multiplayer browser games with a friend on one keyboard or online at BTW game—instant sports, racing, and duels.",
        "h1": "Best two-player browser games",
        "intro": "Two-player browser games make it easy to jump into head-to-head sports, racing, and party matches with a friend right from the browser.",
        "selectors": {
            "categories": ["Two Player", "Multiplayer", "Sports", "Racing"],
        },
        "sections": [
            ("Shared keyboard & quick matches", "Many two-player titles use WASD for player one and arrow keys for player two, so you can start a match in seconds."),
            ("Competitive & cooperative picks", "Browse sports duels, chaotic physics battles, and quick racing heats depending on how competitive you want the session to be."),
        ],
        "faq": [
            ("Can two people play on one keyboard?", "Many two-player browser games support shared-keyboard controls like WASD and Arrow keys. Check each game's controls card before starting."),
            ("Are these two-player games free to play?", "Yes. These picks open as free browser games without downloading an installer from BTW game."),
        ],
    },
    {
        "slug": "io-games",
        "title": "Best Free .io Browser Games",
        "description": "Jump into fast-paced free .io browser games on BTW game featuring instant multiplayer lobbies, competitive arena action, and zero downloads.",
        "h1": "Best free .io browser games",
        "intro": ".io games are lightweight multiplayer arena games built for fast matchmaking, clear progression loops, and instant restarts right in your browser.",
        "selectors": {
            "categories": ["io Games", "Multiplayer", "Action", "Shooter"],
        },
        "sections": [
            ("Instant arena loops", "Good .io games drop you straight into the arena with simple movement rules and clear visual feedback."),
            ("Tips for new rounds", "Use your first minute to test camera speed, movement responsiveness, and safe farming routes before taking risky fights."),
        ],
        "faq": [
            ("What are .io games?", ".io games are browser-based multiplayer or arena games designed for quick rounds, simple controls, and fast restarts."),
            ("Do .io games require an account?", "You can browse BTW game without an account. Some individual multiplayer game providers offer optional or required accounts for saving progress."),
        ],
    },
]

CATEGORY_GUIDES.update({
    "Arcade": {
        "title": "Free arcade games",
        "intro": "Arcade games are quick to understand, fast to replay, and built around simple goals that feel good in short browser sessions.",
        "sections": [
            ("Instant-play games", "Arcade games work well when you want a clear objective, quick feedback, and a short round."),
            ("Classic energy", "Try Action for more pressure, Puzzle for more thinking, or Runner for rhythm and timing."),
        ],
        "faq": [
            ("What are arcade games?", "Arcade games are easy-to-start games with compact rules, quick rounds, and score-focused play."),
            ("Do arcade games need downloads?", "No. The arcade games on BTW game run in the browser."),
        ],
    },
    "Match & Merge": {
        "title": "Free match and merge games",
        "intro": "Match and merge games are about spotting patterns, combining pieces, clearing boards, and building satisfying chains.",
        "sections": [
            ("Match, sort, and connect", "Look for tiles, bubbles, fruit, jewels, or blocks that can be matched, merged, sorted, or linked."),
            ("Relaxed puzzle loops", "These games are good for players who want puzzle structure without heavy controls."),
        ],
        "faq": [
            ("What are match and merge games?", "They are puzzle games where you combine, match, sort, or connect items to clear goals."),
            ("Are match games good for short breaks?", "Yes. Most boards and levels are compact enough for quick browser sessions."),
        ],
    },
    "Mahjong & Card": {
        "title": "Free mahjong and card games",
        "intro": "Mahjong, solitaire, chess, and card-style games give you slower decisions, clear boards, and familiar rules in the browser.",
        "sections": [
            ("Board and card classics", "This category groups tile matching, solitaire, mahjong, chess, and similar table games."),
            ("Calmer play", "Try Puzzle for broader logic games or Strategy for deeper planning."),
        ],
        "faq": [
            ("What games are in this category?", "Mahjong, solitaire, chess, card games, and related board-style browser games."),
            ("Can I play mahjong and card games free?", "Yes. Open a game page and play directly in your browser."),
        ],
    },
    "Word & Trivia": {
        "title": "Free word and trivia games",
        "intro": "Word and trivia games focus on letters, clues, questions, memory, and quick knowledge checks.",
        "sections": [
            ("Think with words", "Look for spelling, word building, quiz, and guessing games when you want a lighter mental challenge."),
            ("Nearby shelves", "Puzzle and Casual are good next categories if you want similar short-session play."),
        ],
        "faq": [
            ("What are word and trivia games?", "They are browser games based on words, clues, questions, guessing, or knowledge."),
            ("Are word games free here?", "Yes. These games can be played free on BTW game."),
        ],
    },
    "Driving": {
        "title": "Free driving games",
        "intro": "Driving games cover cars, trucks, buses, bikes, taxis, traffic runs, drifting, and open vehicle challenges.",
        "sections": [
            ("Vehicle control", "Choose driving games when you want steering, braking, traffic, stunt routes, or vehicle handling."),
            ("More speed", "Try Racing for competition or Parking for tighter precision challenges."),
        ],
        "faq": [
            ("Are driving games different from racing games?", "Driving games focus on vehicles and control, while racing games focus more on speed and competition."),
            ("Can I play driving games without downloads?", "Yes. BTW game driving games open in the browser."),
        ],
    },
    "Parking": {
        "title": "Free parking games",
        "intro": "Parking games are precise driving challenges where turns, timing, spacing, and careful movement matter.",
        "sections": [
            ("Precision driving", "Park, reverse, avoid obstacles, and learn the route before trying to move faster."),
            ("Related driving games", "Try Driving for broader vehicle play or Racing when you want speed."),
        ],
        "faq": [
            ("What are parking games?", "Parking games are vehicle games focused on careful movement and positioning."),
            ("Are parking games hard?", "Some are tricky, but quick restarts make them easy to practice."),
        ],
    },
    "Soccer": {
        "title": "Free soccer games",
        "intro": "Soccer games turn shots, passes, penalties, tournaments, and arcade matches into fast browser play.",
        "sections": [
            ("Quick football matches", "Try penalty kicks, head soccer, random soccer, and short match formats."),
            ("More sports", "Basketball and Sports offer nearby competitive games."),
        ],
        "faq": [
            ("Can I play soccer games online free?", "Yes. Soccer games on BTW game are free browser games."),
            ("Are soccer games quick to start?", "Most soccer games here start fast and fit short sessions."),
        ],
    },
    "Basketball": {
        "title": "Free basketball games",
        "intro": "Basketball games focus on shots, hoops, timing, dunks, arcade matches, and quick scoring challenges.",
        "sections": [
            ("Hoops and timing", "Use basketball games when you want short skill attempts or compact competitive matches."),
            ("Nearby games", "Try Sports for more events or Two Player for local matchups."),
        ],
        "faq": [
            ("What basketball games can I play?", "BTW game includes hoop, dunk, and arcade basketball browser games."),
            ("Do basketball games need installs?", "No. They run directly in the browser."),
        ],
    },
    "Sniper": {
        "title": "Free sniper games",
        "intro": "Sniper games slow shooter play down into aim, timing, target selection, and accuracy challenges.",
        "sections": [
            ("Aim carefully", "Sniper games reward patience, clean shots, and reading the scene before acting."),
            ("More shooting", "Try Shooter for broader arena, action, and combat games."),
        ],
        "faq": [
            ("What are sniper games?", "Sniper games are shooting games focused on precision and target accuracy."),
            ("Are sniper games suitable for all players?", "Some include combat themes, so younger players should choose with adult guidance."),
        ],
    },
    "Horror": {
        "title": "Free horror games",
        "intro": "Horror games use suspense, monsters, escape routes, haunted spaces, and tense moments for players who want a scarier challenge.",
        "sections": [
            ("Escape and survive", "Many horror games ask you to avoid danger, explore rooms, and react quickly."),
            ("Choose carefully", "Try Adventure for lighter exploration or Survival for pressure without as much scare focus."),
        ],
        "faq": [
            ("Are horror games for kids?", "Not always. Horror games may include scary themes, so families should choose carefully."),
            ("Can horror games be played in the browser?", "Yes. The horror games listed here are browser games."),
        ],
    },
    "Survival": {
        "title": "Free survival games",
        "intro": "Survival games focus on staying alive, adapting, fighting hazards, collecting resources, or outlasting enemies.",
        "sections": [
            ("Stay alive", "Watch your surroundings, learn threats, and use each attempt to last longer."),
            ("Related pressure", "Try Action, Shooter, or Strategy for similar challenge from different angles."),
        ],
        "faq": [
            ("What are survival games?", "Survival games ask players to stay alive against hazards, enemies, or resource pressure."),
            ("Are survival games free on BTW game?", "Yes. These games can be played free in the browser."),
        ],
    },
    "Obby": {
        "title": "Free obby games",
        "intro": "Obby games are obstacle-course challenges built around jumps, routes, timing, and frequent retries.",
        "sections": [
            ("Obstacle courses", "Jump across platforms, avoid hazards, and improve each route through practice."),
            ("Similar movement games", "Try Parkour, Platformer, and Runner when you want more movement-focused games."),
        ],
        "faq": [
            ("What is an obby game?", "An obby is an obstacle-course game focused on jumps, timing, and platform routes."),
            ("Are obby games good for quick play?", "Yes. Short attempts and quick restarts make them easy to sample."),
        ],
    },
    "Platformer": {
        "title": "Free platformer games",
        "intro": "Platformer games focus on jumping, routes, hazards, timing, and moving through stages with readable controls.",
        "sections": [
            ("Jump and move", "Platformer games reward timing, spacing, and learning the level layout."),
            ("Nearby categories", "Parkour and Runner are good choices when you want faster movement challenges."),
        ],
        "faq": [
            ("What are platformer games?", "Platformer games ask you to move across platforms, avoid hazards, and reach goals."),
            ("Can platformer games be played free?", "Yes. Platformer games here are free browser games."),
        ],
    },
    "Runner": {
        "title": "Free runner games",
        "intro": "Runner games are built around movement, dodging, collecting, and quick reactions through a forward-moving challenge.",
        "sections": [
            ("Endless movement", "Runner games often use lanes, jumps, slides, turns, and quick restarts."),
            ("More timing games", "Try Parkour, Platformer, or Arcade for related timing challenges."),
        ],
        "faq": [
            ("What are runner games?", "Runner games focus on moving forward, avoiding obstacles, and lasting as long as possible."),
            ("Are runner games easy to start?", "Yes. Most runner games use simple controls and short rounds."),
        ],
    },
    "Management": {
        "title": "Free management games",
        "intro": "Management games are about running systems, upgrading businesses, serving customers, organizing resources, and making better choices over time.",
        "sections": [
            ("Build and improve", "Manage shops, farms, restaurants, cities, teams, or other small systems."),
            ("Related progress games", "Try Simulation for role play or Idle & Clicker for upgrade loops."),
        ],
        "faq": [
            ("What are management games?", "Management games ask you to organize resources, upgrades, customers, or systems."),
            ("Are management games relaxing?", "Many are, though some include timers and busy routines."),
        ],
    },
    "Idle & Clicker": {
        "title": "Free idle and clicker games",
        "intro": "Idle and clicker games turn taps, upgrades, and small choices into steady progress you can check in short sessions.",
        "sections": [
            ("Upgrade loops", "Click, earn, improve, unlock, and watch the game grow over time."),
            ("Simple progress", "These games are good when you want low-pressure goals and visible rewards."),
        ],
        "faq": [
            ("What are idle and clicker games?", "They use repeated taps, upgrades, and automatic progress loops."),
            ("Can I play clicker games quickly?", "Yes. They are built for short checks and easy restarts."),
        ],
    },
    "Dress Up": {
        "title": "Free dress up games",
        "intro": "Dress up games focus on outfits, styling, characters, colors, and playful fashion choices.",
        "sections": [
            ("Style characters", "Choose clothes, looks, themes, and accessories in simple browser games."),
            ("More creative play", "Try Beauty for salon and makeup games or Casual for lighter quick games."),
        ],
        "faq": [
            ("What are dress up games?", "Dress up games let players style characters with outfits, colors, and accessories."),
            ("Are dress up games free?", "Yes. Dress up games here are free browser games."),
        ],
    },
    "Beauty": {
        "title": "Free beauty games",
        "intro": "Beauty games cover makeup, salons, nails, spa routines, makeovers, and creative styling.",
        "sections": [
            ("Salon routines", "Try makeup, nails, hair, skin care, and makeover challenges."),
            ("Related creative games", "Dress Up and Cooking are nearby casual categories with clear routines."),
        ],
        "faq": [
            ("What are beauty games?", "Beauty games focus on makeup, salons, nails, makeovers, and styling routines."),
            ("Can beauty games be played online?", "Yes. They run directly in the browser."),
        ],
    },
    "Two Player": {
        "title": "Free two player games",
        "intro": "Two player games are made for shared play, local duels, quick matches, and competitive rounds with simple controls.",
        "sections": [
            ("Play together", "Look for duels, random sports, fighting, racing, and party games."),
            ("More competition", "Multiplayer and io Games offer nearby online-style competition."),
        ],
        "faq": [
            ("What are two player games?", "Two player games are designed for two people to play or compete in the same game."),
            ("Are two player games free?", "Yes. The two player games here are free browser games."),
        ],
    },
    "Multiplayer": {
        "title": "Free multiplayer games",
        "intro": "Multiplayer games focus on shared competition, online arenas, co-op moments, and fast browser rounds.",
        "sections": [
            ("Shared competition", "Compete, cooperate, survive, or score against other players."),
            ("Nearby categories", "io Games, Shooter, and Two Player all overlap with multiplayer play."),
        ],
        "faq": [
            ("What are multiplayer games?", "Multiplayer games are built around playing with or against other players."),
            ("Do multiplayer games need downloads?", "No. The games listed here open from the browser."),
        ],
    },
    "Tower Defense": {
        "title": "Free tower defense games",
        "intro": "Tower defense games ask you to place, upgrade, and plan defenses against waves of enemies or hazards.",
        "sections": [
            ("Plan your defense", "Choose where to build, when to upgrade, and how to stop each wave."),
            ("More planning games", "Try Strategy for broader planning or Action for faster pressure."),
        ],
        "faq": [
            ("What are tower defense games?", "Tower defense games involve building defenses and stopping waves of enemies."),
            ("Are tower defense games strategy games?", "Yes. They are a focused type of strategy game."),
        ],
    },
})

def clean_text(value):
    """Clean known mojibake patterns while preserving normal game names."""
    if value is None:
        return value
    text = str(value)
    for bad, good in MOJIBAKE_REPLACEMENTS.items():
        text = text.replace(bad, good)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def clean_value(value):
    """Recursively clean strings inside common JSON-like values."""
    if isinstance(value, str):
        return clean_text(value)
    if isinstance(value, list):
        return [clean_value(item) for item in value]
    if isinstance(value, dict):
        return {clean_text(key): clean_value(item) for key, item in value.items()}
    return value

def slugify(value):
    text = clean_text(value or "")
    text = text.lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = re.sub(r"-+", "-", text).strip("-")
    return text or "games"

def normalize_slug(value):
    return slugify(value)

def category_text(game_data):
    values = [
        game_data.get('slug'),
        game_data.get('title'),
        game_data.get('description'),
        game_data.get('source_page_title'),
    ]
    values.extend(game_data.get('tags') or [])
    return clean_text(" ".join(str(value) for value in values if value)).lower()

def has_any(text, keywords):
    return any(keyword in text for keyword in keywords)

def has_word(text, words):
    return any(re.search(rf"(^|[^a-z0-9]){re.escape(word)}([^a-z0-9]|$)", text) for word in words)

def classify_game_category(game_data):
    """Choose one primary category from title, slug, tags, and description."""
    text = category_text(game_data)
    slug = normalize_slug(game_data.get('slug') or game_data.get('id') or game_data.get('title'))
    title = clean_text(game_data.get('title') or '').lower()

    # Strong series and brand rules first.
    if has_any(text, ["papa's", "papas-", "pizzeria", "burgeria", "freezeria", "donuteria", "cupcakeria", "sushiria", "bakeria", "wingeria", "taco mia"]):
        return "Cooking"
    if has_any(text, ["five nights", "fnaf", "freddy", "granny", "backrooms", "poppy", "haunted", "horror", "scary", "nightmare", "dreader"]):
        return "Horror"
    if has_any(text, ["fireboy", "watergirl", "vex-", "vex ", "fancy pants", "electric man"]):
        return "Platformer"
    if has_any(text, ["flappy bird", "pacman", "pac-man"]):
        return "Arcade"

    # Precise subcategories before broad genres.
    if has_any(text, ["tower defense", "tower defence", "bloons", "defense war", "defence war", "backpack block td"]):
        return "Tower Defense"
    if has_any(text, ["sniper", "marksman", "sharpshooter", "sharp shooter"]):
        return "Sniper"
    if has_any(text, ["parking", "park me", "car out"]) and not has_any(text, ["parkour", "park "]):
        return "Parking"
    if has_any(text, ["mahjong", "solitaire", "freecell", "blackjack", "yatzy", "ludo", "chess", "card", "cards", "billiards", "pool elite"]):
        return "Mahjong & Card"
    if has_word(text, ["word", "words", "trivia", "quiz", "guess", "scramble", "knowledge", "crossword"]):
        return "Word & Trivia"
    if has_any(text, ["idle", "clicker", "tycoon", "incremental", "tap tap", "spacebar clicker"]):
        return "Idle & Clicker"
    if has_word(text, ["makeup", "beauty", "salon", "nail", "spa", "makeover", "skincare", "cosmetics", "barber"]):
        return "Beauty"
    if has_any(text, ["dress up", "dress-up", "fashion", "outfit", "wardrobe", "princess dress", "dollhouse", "avatar maker"]):
        return "Dress Up"
    if has_any(text, ["2 player", "two player", "two-player", "duel", "random", "with friends", "party game", "local multiplayer"]):
        return "Two Player"
    if has_any(text, ["obby", "obstacle course"]):
        return "Obby"
    if has_any(text, ["parkour", "only up", "platform parkour"]):
        return "Parkour"
    if has_any(text, ["runner", "subway", "tomb runner", "run 3", "run-3", "run away", "endless run", "running game", "snow rider", "slope run", "slope-"]):
        return "Runner"
    if has_any(text, ["platformer", "platform game", "jumping platform", "geometry dash", "geometry jump", "geometry arrow", "red ball", "jump jump"]):
        return "Platformer"
    if has_any(text, ["restaurant", "cooking", "cook ", "kitchen", "pizza", "burger", "food festival", "donut", "ice cream", "bbq"]):
        return "Cooking"
    if has_any(text, ["management", "manage", "supermarket", "hotel", "hospital", "shop", "mall", "business", "farm", "organizer", "organize", "storage", "cash tycoon"]):
        return "Management"
    if has_any(text, ["survival", "survive", "survivor", "raft", "doomsday", "apocalypse"]):
        return "Survival"

    # Vehicle categories.
    if has_any(text, ["drift", "racing", "race ", "race-", "grand prix", "rally", "speed racing"]):
        return "Racing"
    if has_word(text, ["car", "cars", "truck", "bus", "taxi", "bike", "motor", "moto", "vehicle", "driving", "drive", "driver", "traffic", "highway", "boat"]) or has_any(slug, ["train-simulator", "airplane", "plane-", "-plane"]):
        return "Driving"

    # Sports subcategories.
    if has_any(text, ["soccer", "football", "penalty", "head soccer"]):
        return "Soccer"
    if has_any(text, ["basketball", "basket ", "hoop", "dunk"]):
        return "Basketball"
    if has_any(text, ["golf", "tennis", "rugby", "ski ", "ski-", "sport", "sports", "bowling", "ping pong", "tabletennis"]):
        return "Sports"

    # Combat and competitive categories.
    if has_any(text, ["shoot", "shooter", "gun", "fps", "tank", "bullet", "weapon", "aim", "archery", "archer"]):
        return "Shooter"
    if ".io" in title or slug.endswith("-io") or has_any(text, [" io game", "io games", "arena io", "multiplayer arena"]):
        return "io Games"
    if has_any(text, ["multiplayer", "online battle", "pvp", "co-op", "co op"]):
        return "Multiplayer"
    if has_any(text, ["strategy", "battle simulator", "war ", "wars", "kingdom", "empire", "legion", "chess classic"]):
        return "Strategy"
    if has_any(text, ["action", "fight", "fighter", "combat", "battle", "warrior", "ninja", "hero", "monster", "zombie", "attack", "assault"]):
        return "Action"

    # Puzzle families after more specific cards/word/match cases.
    if has_any(text, ["match", "merge", "bubble", "tile", "jewel", "candy", "fruit", "sort", "connect", "link", "2048", "water sort", "block puzzle", "tetris", "blast", "pop stone"]):
        return "Match & Merge"
    if has_any(text, ["puzzle", "logic", "brain", "solve", "hidden", "find", "draw", "pin ", "screw", "rope", "line", "maze", "sudoku"]):
        return "Puzzle"
    declared_genre = re.search(r"\b(arcade|simulation) game\b", clean_text(game_data.get('description') or '').lower())
    if declared_genre:
        return "Arcade" if declared_genre.group(1) == "arcade" else "Simulation"
    if has_word(text, ["simulation", "simulator", "sim", "life", "doctor", "pet", "animal", "craft", "building"]):
        return "Simulation"
    if has_word(text, ["arcade", "classic", "retro", "pixel", "snake", "pac-man", "flappy"]):
        return "Arcade"

    current = clean_text(game_data.get('category_name') or game_data.get('category') or '')
    if current in CATEGORY_ORDER:
        return current
    return "Casual"

def apply_primary_category_fallbacks(games):
    counts = {}
    for game in games:
        category = game.get('category_name')
        if category:
            counts[category] = counts.get(category, 0) + 1
    for game in games:
        category = game.get('category_name')
        fallback = THIN_CATEGORY_FALLBACKS.get(category)
        if fallback and counts.get(category, 0) < MIN_PRIMARY_CATEGORY_GAMES:
            game['thin_category_name'] = category
            game['category_name'] = fallback
    return games

def normalize_game_data(game_data):
    cleaned = clean_value(normalize_source_metrics(game_data))
    original_slug = cleaned.get('slug') or cleaned.get('id') or cleaned.get('title')
    cleaned['original_slug'] = clean_text(original_slug)
    cleaned['slug'] = normalize_slug(original_slug)
    observations = {key: value for key, value in cleaned.items() if key.startswith(('player_', 'editorial_'))}
    facts = FACT_CHECKS.get(cleaned['slug'], {})
    current_check = catalog_datetime(cleaned.get('source_checked_at'))
    saved_check = catalog_datetime(facts.get('source_checked_at') or facts.get('source_check_attempted_at'))
    if current_check and saved_check and current_check > saved_check:
        # Preserve independent observation records, but never replace newer provider facts.
        cleaned.update({key: value for key, value in facts.items() if key.startswith(('player_', 'editorial_'))})
    else:
        cleaned.update(facts)
    for prefix, date_key in (('player_', 'player_checked_at'), ('editorial_', 'editorial_reviewed_at')):
        existing_date = catalog_datetime(observations.get(date_key))
        saved_date = catalog_datetime(facts.get(date_key))
        if existing_date and (not saved_date or existing_date > saved_date):
            for key in list(cleaned):
                if key.startswith(prefix):
                    cleaned.pop(key)
            cleaned.update({key: value for key, value in observations.items() if key.startswith(prefix)})
    if cleaned.get('source') == 'minigame' and cleaned.get('source_category_evidence') != 'provider_metadata':
        cleaned.pop('source_category_name', None)
    if cleaned.get('title'):
        cleaned['title'] = clean_text(cleaned['title']).replace('JailBreak', 'Jailbreak')
    if not cleaned.get('category_name') and cleaned.get('category'):
        cleaned['category_name'] = cleaned.get('category')
    if cleaned.get('category_name') == 'Clicker':
        cleaned['category_name'] = 'Idle & Clicker'
    controls = cleaned.get('controls') or {}
    generic_controls = {"Mouse": "Click and interact", "Arrow Keys": "Navigate", "Spacebar": "Action"}
    if controls == generic_controls or (cleaned.get('source') == 'minigame' and cleaned.get('content_parse_version') != 2):
        controls = {}
    cleaned['controls'] = {clean_source_text(key): clean_source_text(value) for key, value in controls.items()}
    guide = cleaned.get('content_guide') or {}
    if 'Source description' in guide.get('provenance', '') and 'reviewed_on' in guide:
        guide = guide.copy()
        guide['source_checked_on'] = guide.pop('reviewed_on')
        cleaned['content_guide'] = guide
    return apply_catalog_provenance(cleaned)

def prepare_catalog(games):
    prepared = [normalize_game_data(game) for game in games if not has_blocked_embed(game)]
    for game in prepared:
        game.setdefault('previous_category_name', game.get('category_name') or 'Casual')
        guide = game_guide(game)
        game['category_name'] = guide.get('category_name') or classify_game_category(game)
    apply_primary_category_fallbacks(prepared)
    for game in prepared:
        game['standardized_tags'] = standardize_game_tags(game)
    return prepared

def game_guide(game):
    guide = (GAME_GUIDES.get(game.get('slug')) or game.get('content_guide') or {}).copy()
    # The legacy importer stamped reviewed_on automatically. It is source evidence,
    # not a record of a person reviewing or playing the game.
    if game.get('source') == 'crazygames' and 'Source description' in guide.get('provenance', ''):
        guide.setdefault('source_checked_on', guide.pop('reviewed_on', None))
    return guide

def truncate(text, length=160):
    text = clean_text(text or "")
    if len(text) <= length:
        return text
    return text[:length - 3].rstrip() + "..."

def write_html_file(path, content):
    Path(path).write_text("\n".join(line.rstrip() for line in content.splitlines()) + "\n", encoding="utf-8")

def site_absolute_url(url):
    url = clean_text(url or "")
    if not url:
        return SITE_IMAGE
    if url.startswith("http://") or url.startswith("https://"):
        return url
    if url.startswith("/"):
        return f"{SITE_URL}{url}"
    return f"{SITE_URL}/{url.lstrip('/')}"

def sentence_join(parts):
    return " ".join(part for part in (clean_text(part) for part in parts) if part)

def build_unique_page_title(title, category_name, slug=None):
    guide = GAME_GUIDES.get(slug, {})
    if guide.get("page_title"):
        return f"{guide['page_title']} | BTW game"
    clean_title = clean_text(title or "Game")
    category = clean_text(category_name or "Browser")
    candidates = [
        f"Play {clean_title} Online Free - {category} Game | BTW game",
        f"Play {clean_title} Online Free | BTW game",
        f"{clean_title} - Free Online Game | BTW game",
        f"{clean_title} | BTW game",
    ]
    for candidate in candidates:
        if len(candidate) <= 60:
            return candidate
    return candidates[-1]

def describe_play_style(category_name, tags):
    tag_text = ", ".join(clean_text(tag).lower() for tag in (tags or [])[:3] if tag)
    category = clean_text(category_name or "browser").lower()
    if tag_text:
        return f"It sits in the {category} shelf with {tag_text} signals, so the page is useful when you want to compare similar games before opening a session."
    return f"It sits in the {category} shelf, so the page is useful when you want a quick browser session without sorting through the full catalog."

def describe_embed_source(iframe_url):
    url = clean_text(iframe_url or "").lower()
    if "crazygames.com" in url:
        return "This page uses an embedded CrazyGames player when the publisher-provided iframe is available."
    if "onlinegames.io" in url or "cloud.onlinegames.io" in url:
        return "This page uses an embedded OnlineGames.io player when that browser build is available."
    if "gamemonetize.com" in url:
        return "This page uses an embedded HTML5 game player supplied through a game distribution network."
    if "playhop.com" in url:
        return "This page uses an embedded Playhop browser player."
    if "turbowarp.org" in url:
        return "This page uses a TurboWarp browser embed for the playable build."
    if iframe_url:
        return "This page uses an embedded third-party browser player for the playable build."
    return "If no embedded player is available, use the related games section to choose another browser game."

BOILERPLATE_DESC_PATTERNS = (
    re.compile(r'play\s+.+?\s+free\s+online\s+at\s+minigame\b.*', re.I),
    re.compile(r'\bno\s+download\s+or\s+(?:login|account)s?\s+required\.?', re.I),
    re.compile(r'\bwithout\s+downloads?\s+or\s+accounts?\.?', re.I),
    re.compile(r'\bno\s+accounts?\s+(?:needed|required)\.? ', re.I),
)

def trim_sentence(text, limit=620):
    text = clean_text(text)
    if len(text) <= limit:
        return text
    chunk = text[:limit]
    for sep in ('. ', '! ', '? '):
        idx = chunk.rfind(sep)
        if idx >= int(limit * 0.55):
            return chunk[:idx + 1].strip()
    return chunk.rsplit(' ', 1)[0].rstrip(' ,;:') + '...'

def clean_source_description(text):
    cleaned = clean_text(text or "")
    if not cleaned:
        return ""
    lower = cleaned.lower()
    if "at minigame" in lower and lower.startswith("play "):
        return ""
    for pattern in BOILERPLATE_DESC_PATTERNS:
        cleaned = pattern.sub("", cleaned)
    cleaned = clean_text(cleaned)
    if len(cleaned) < 40:
        return ""
    if cleaned.lower().startswith("no download") or "no accounts" in cleaned.lower():
        return ""
    return cleaned

def build_original_summary(title, category_name, tags, rating, total_plays, guide=None, description=None, long_description=None):
    guide = guide or {}
    if guide.get('summary'):
        return guide['summary']
    short_desc = clean_source_description(description)
    if short_desc:
        return trim_sentence(short_desc, 220)
    long_desc = clean_source_description(long_description)
    if long_desc:
        return trim_sentence(long_desc, 220)
    return f"{title} is a {clean_text(category_name).lower()} browser game on BTW game. Check the controls below and open the embedded player to start."

def build_mode_notes(title, category_name, tags):
    if category_name in {"Multiplayer", "io Games"}:
        return (
            "The main loop is competitive: load into a round, read the map quickly, and improve by surviving longer or taking better positions. "
            "Use the first minute to test movement, aiming, camera speed, and how fast a restart happens."
        )
    if category_name in {"Racing", "Driving", "Parking"}:
        return (
            "The session is built around clean driving. Start slower than you think, learn how the vehicle turns, then push for better speed once you know where crashes happen."
        )
    if category_name in {"Puzzle", "Match & Merge", "Word & Trivia", "Mahjong & Card"}:
        return (
            "The best approach is to read the board before moving. Look for forced moves, blocked pieces, and short combinations instead of clicking the first available option."
        )
    if category_name in {"Cooking", "Management", "Idle & Clicker", "Simulation"}:
        return (
            "The page works best as a loop game: learn the order of tasks, repeat the routine, then use upgrades or better timing to make the next round smoother."
        )
    if category_name in {"Platformer", "Runner", "Parkour", "Obby"}:
        return (
            "The challenge is timing and route memory. Expect a few quick retries while you learn jump distance, obstacle rhythm, and checkpoint placement."
        )
    return (
        "Start with one short attempt, identify the win condition, then decide whether the game rewards speed, careful planning, or repeated practice."
    )

def build_compatibility_notes(title, iframe_url, supported_devices=None):
    source_note = describe_embed_source(iframe_url)
    return sentence_join([
        f"The source lists {title} for {', '.join(supported_devices)} browser play." if supported_devices else f"Open {title} in a modern browser. Device support depends on the embedded build.",
        "Use the controls listed for this game; keyboard, mouse, and touch support can differ between devices.",
        source_note,
    ])

def build_loading_help(title):
    return (
        f"If {title} stays on the loading screen, refresh once, disable strict script blocking for this page, and try a current Chrome, Edge, Safari, or Firefox build. "
        "School, office, VPN, or private DNS filters can block third-party game iframes; if that happens, the page shell may load while the playable area remains blank."
    )

def build_rights_notice(title, iframe_url):
    source_note = describe_embed_source(iframe_url)
    return (
        f"BTW game is an independent catalog and is not the official publisher of {title}. "
        f"Names, artwork, and playable builds belong to their respective owners. {source_note} "
        "If a rights holder wants attribution updated or an embed removed, the contact page is the right channel."
    )

def category_slug(category):
    return slugify(category)

def category_url(category):
    return f"/categories/{category_slug(category)}"

def category_full_url(category):
    return f"{SITE_URL}{category_url(category)}"

def game_url(slug):
    return f"/games/{normalize_slug(slug)}"

def game_full_url(slug):
    return f"{SITE_URL}{game_url(slug)}"

def thumbnail_cache_filename(url, slug):
    parsed = urlparse(url)
    source_key = f"{THUMBNAIL_VERSION}:{parsed.netloc}{parsed.path}?{parsed.query}"
    digest = hashlib.sha1(source_key.encode("utf-8")).hexdigest()[:12]
    safe_slug = normalize_slug(slug or digest)[:80] or "game"
    return f"{safe_slug}-{digest}.webp"

def cover_resize(image, image_module, width, height):
    source_width, source_height = image.size
    target_ratio = width / height
    source_ratio = source_width / source_height

    if source_ratio > target_ratio:
        crop_width = int(source_height * target_ratio)
        left = (source_width - crop_width) // 2
        box = (left, 0, left + crop_width, source_height)
    else:
        crop_height = int(source_width / target_ratio)
        top = (source_height - crop_height) // 2
        box = (0, top, source_width, top + crop_height)

    return image.crop(box).resize((width, height), image_module.Resampling.LANCZOS)

def cache_remote_thumbnail(url, slug, session, image_module):
    url = clean_text(url)
    if not url or url.startswith("/"):
        return url
    if not (url.startswith("http://") or url.startswith("https://")):
        return url

    os.makedirs(THUMBNAIL_CACHE_DIR, exist_ok=True)
    filename = thumbnail_cache_filename(url, slug)
    output_path = os.path.join(THUMBNAIL_CACHE_DIR, filename)
    public_path = f"/assets/thumbnails/{filename}"
    if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
        return public_path

    try:
        response = session.get(url, timeout=THUMBNAIL_TIMEOUT, headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()
        image = image_module.open(BytesIO(response.content)).convert("RGB")
        cover_resize(image, image_module, THUMBNAIL_WIDTH, THUMBNAIL_HEIGHT).save(
            output_path,
            "WEBP",
            quality=THUMBNAIL_QUALITY,
            method=6
        )
        return public_path
    except Exception:
        return url

def cache_game_thumbnails(games):
    try:
        from PIL import Image
    except ImportError:
        print("⚠️  Pillow is not installed; skipping local thumbnail cache. Run `python3 -m pip install -r requirements.txt`.")
        return games

    candidates = []
    for index, game in enumerate(games):
        source_url = clean_text(game.get("thumbnail_url") or game.get("thumbnail") or "")
        if source_url:
            candidates.append((index, game, source_url))

    cached = 0
    remote = len(games) - len(candidates)

    def cache_one(item):
        index, game, source_url = item
        session = requests.Session()
        game.setdefault("original_thumbnail_url", source_url)
        local_url = cache_remote_thumbnail(source_url, game.get("slug"), session, Image)
        return index, source_url, local_url

    total = len(candidates)
    print(f"🖼️  Preparing thumbnail cache for {total} images...")
    with ThreadPoolExecutor(max_workers=THUMBNAIL_WORKERS) as executor:
        futures = [executor.submit(cache_one, item) for item in candidates]
        for processed, future in enumerate(as_completed(futures), 1):
            index, source_url, local_url = future.result()
            if local_url != source_url:
                cached += 1
                games[index]["thumbnail_url"] = local_url
                games[index]["thumbnail"] = local_url
            else:
                remote += 1
            if processed % 100 == 0 or processed == total:
                print(f"🖼️  Thumbnail cache progress: {processed}/{total}")
    print(f"🖼️  Thumbnail cache ready: {cached} local, {remote} remote/empty")
    return games

def get_fallback_label(title):
    words = [word for word in re.split(r"\s+", clean_text(title or "")) if word]
    return ''.join(word[0] for word in words[:2]).upper() or 'PLAY'

def matches_category(game, category):
    if category == "all":
        return True
    labels = [game.get('category_name'), game.get('category')]
    labels.extend(game.get('standardized_tags') or [])
    labels.extend(game.get('tags') or [])
    normalized = {clean_text(label).lower() for label in labels if label}
    return clean_text(category).lower() in normalized

def get_all_categories(games):
    primary_counts = {}
    for game in games:
        category = game.get('category_name')
        if category:
            primary_counts[category] = primary_counts.get(category, 0) + 1
    found = []
    for category in CATEGORY_ORDER:
        if not primary_counts.get(category, 0):
            continue
        if any(matches_category(game, category) for game in games):
            found.append(category)
    primary = sorted({game.get('category_name') for game in games if game.get('category_name')})
    for category in primary:
        if primary_counts.get(category, 0) and category not in found:
            found.append(category)
    return found

def category_guide(category):
    if category in CATEGORY_GUIDES:
        return CATEGORY_GUIDES[category]
    title = clean_text(category or "Games")
    return {
        "title": f"Free {title.lower()} games",
        "intro": f"Browse free {title.lower()} games on BTW game. Pick a browser game, open the page, and start playing without downloads.",
        "sections": [
            (f"Play {title.lower()} games online", f"This category collects quick {title.lower()} games for casual browser play."),
            ("Find your next game", "Use the game cards below to compare titles, categories, ratings, and quick-play options."),
        ],
        "faq": [
            (f"Are {title.lower()} games free?", f"Yes. The {title.lower()} games listed here can be played free in the browser."),
            ("Do I need to download anything?", "No. Open a game page and play directly in your browser."),
        ],
    }

def fetch_game_data_from_db(slug):
    """Fetch game data directly from database"""
    try:
        from app import create_app, db
        from models import Game, game_schema

        app = create_app()
        with app.app_context():
            game = Game.query.filter_by(slug=slug, is_active=True).first()
            if game:
                return game_schema.dump(game)
            return None
    except Exception as e:
        print(f"❌ Database error for {slug}: {e}")
        return None

def fetch_game_data(slug):
    """Fetch game data from database first, fallback to API"""
    # Try database first
    game_data = fetch_game_data_from_db(slug)
    if game_data:
        return game_data

    # Fallback to API if database fails
    try:
        response = requests.get(f"{BASE_URL}/api/games/slug/{slug}")
        if response.status_code == 200:
            return response.json()['game']
        else:
            print(f"Error fetching {slug}: {response.status_code}")
            return None
    except Exception as e:
        print(f"Error fetching {slug}: {e}")
        return None

def fetch_related_games_from_db(category_name, exclude_slug, limit=6):
    """Fetch related games from database"""
    try:
        from app import create_app, db
        from models import Game, Category, games_schema

        app = create_app()
        with app.app_context():
            # Find category
            category = Category.query.filter_by(name=category_name).first()
            if not category:
                return []

            # Get related games
            games = Game.query.filter(
                Game.category_id == category.id,
                Game.slug != exclude_slug,
                Game.is_active == True
            ).order_by(Game.total_plays.desc()).limit(limit).all()

            return games_schema.dump(games)
    except Exception as e:
        print(f"❌ Database error fetching related games: {e}")
        return []

def fetch_related_games(category_name, exclude_slug, limit=6):
    """Fetch related games from database first, fallback to API"""
    # Try database first
    related = fetch_related_games_from_db(category_name, exclude_slug, limit)
    if related:
        return related

    # Fallback to API
    try:
        response = requests.get(f"{BASE_URL}/api/games", params={
            'category': category_name,
            'per_page': limit + 1  # Get one extra to exclude current game
        })
        if response.status_code == 200:
            games = response.json()['games']
            # Exclude current game and limit results
            related = [g for g in games if g['slug'] != exclude_slug][:limit]
            return related
        else:
            return []
    except Exception as e:
        print(f"Error fetching related games: {e}")
        return []

def standardize_game_tags(game_data):
    """Generate standardized tags based on game data"""
    title = clean_text(game_data.get('title', '')).lower()
    description = clean_text(game_data.get('description', '')).lower()
    category_name = clean_text(game_data.get('category_name', '')).lower()
    iframe_url = game_data.get('iframe_url', '') or game_data.get('game_url', '')

    tags = []

    # Platform tags based on iframe URL
    if 'gamedistribution.com' in iframe_url or 'html5' in iframe_url.lower():
        tags.append('HTML5')
    elif 'unity' in iframe_url.lower():
        tags.append('Unity')
    elif iframe_url and 'html5' not in iframe_url.lower() and 'unity' not in iframe_url.lower():
        tags.append('HTML5')  # Default for browser games

    # Genre tags based on title, description, and category
    genre_keywords = {
        'Action': ['action', 'fight', 'combat', 'battle', 'war', 'shoot', 'gun', 'zombie', 'adventure'],
        'Strategy': ['strategy', 'tower defense', 'defense', 'build', 'manage', 'city', 'empire'],
        'Puzzle': ['puzzle', 'brain', 'logic', 'solve', 'match', 'tetris', 'block'],
        'Match & Merge': ['match', 'merge', 'bubble', 'tile', 'jewel', 'candy', 'fruit', 'sort', 'connect', '2048'],
        'Mahjong & Card': ['mahjong', 'solitaire', 'card', 'cards', 'chess', 'blackjack', 'yatzy', 'ludo'],
        'Word & Trivia': ['word', 'trivia', 'quiz', 'guess', 'crossword', 'scramble'],
        'Racing': ['race', 'racing', 'car', 'drive', 'speed', 'drift', 'bike', 'motorcycle'],
        'Driving': ['car', 'truck', 'bus', 'taxi', 'vehicle', 'traffic', 'highway', 'driving'],
        'Parking': ['parking', 'park me'],
        'Sports': ['sport', 'football', 'soccer', 'basketball', 'tennis', 'golf', 'baseball'],
        'Soccer': ['soccer', 'football', 'penalty'],
        'Basketball': ['basketball', 'basket', 'hoop', 'dunk'],
        'Arcade': ['arcade', 'classic', 'retro', 'pixel', 'old school'],
        'Platformer': ['platform', 'platformer', 'jump'],
        'Parkour': ['parkour', 'only up'],
        'Obby': ['obby', 'obstacle course'],
        'Runner': ['runner', 'endless run', 'subway', 'run', 'dodge'],
        'Simulation': ['simulation', 'sim', 'life', 'city', 'farm', 'cooking', 'restaurant'],
        'Management': ['manage', 'management', 'business', 'shop', 'hotel', 'supermarket', 'organize'],
        'RPG': ['rpg', 'role', 'character', 'level up', 'quest', 'adventure'],
        'Casual': ['casual', 'relaxing', 'simple', 'easy', 'family'],
        'Multiplayer': ['multiplayer', 'vs', 'versus', 'pvp', 'co-op'],
        'Two Player': ['2 player', 'two player', 'duel', 'with friends'],
        'Idle & Clicker': ['clicker', 'click', 'idle', 'incremental', 'tap'],
        'Cooking': ['cooking', 'cook', 'restaurant', 'pizza', 'burger', 'kitchen'],
        'Dress Up': ['dress up', 'fashion', 'outfit', 'wardrobe', 'doll'],
        'Beauty': ['makeup', 'beauty', 'salon', 'nail', 'spa', 'makeover'],
        'Educational': ['educational', 'learn', 'math', 'quiz', 'knowledge'],
        'Horror': ['horror', 'scary', 'fear', 'nightmare', 'ghost', 'monster'],
        'Survival': ['survival', 'survive', 'survivor', 'raft', 'apocalypse'],
        'Shooter': ['shooter', 'shoot', 'gun', 'fps', 'tank', 'bullet', 'weapon'],
        'Sniper': ['sniper', 'marksman'],
        'Tower Defense': ['tower defense', 'defense', 'defence'],
        'Rhythm': ['rhythm', 'music', 'beat', 'dance', 'sound'],
        'Card': ['card', 'poker', 'blackjack', 'solitaire', 'deck']
    }

    content_text = f"{title} {description} {category_name}"

    for genre, keywords in genre_keywords.items():
        if has_word(content_text, keywords):
            tags.append(genre)

    # Special game type tags
    if ".io" in title or normalize_slug(game_data.get('slug')).endswith('-io') or has_word(content_text, ['io']):
        tags.append('IO Game')

    if any(word in content_text for word in ['3d', 'three dimensional']):
        tags.append('3D')

    if any(word in content_text for word in ['2d', 'two dimensional', 'pixel']):
        tags.append('2D')

    # Remove duplicates and ensure we have at least some basic tags
    tags = list(dict.fromkeys(tags))  # Remove duplicates while preserving order

    # Ensure every game has at least HTML5 and one genre tag
    if not any(tag in ['HTML5', 'Unity'] for tag in tags):
        tags.insert(0, 'HTML5')

    if category_name:
        canonical_category = next((category for category in CATEGORY_ORDER if category.lower() == category_name), None)
        if canonical_category:
            tags.append(canonical_category)

    tags = list(dict.fromkeys(tags))

    if not any(tag in genre_keywords.keys() for tag in tags):
        if 'game' in content_text:
            tags.append('Casual')
        else:
            tags.append('Action')

    return tags[:8]  # Limit to 8 tags maximum

def render_game_card(game, priority=False, extra_class="", show_badge=True):
    title = clean_text(game.get('title') or 'Untitled game')
    slug = normalize_slug(game.get('slug') or game.get('id') or title)
    thumbnail = clean_text(game.get('thumbnail_url') or game.get('thumbnail') or '')
    badge = ''
    if show_badge and game.get('is_new'):
        expiry = catalog_datetime(game.get('catalog_added_at'))
        until = (expiry + timedelta(days=14)).isoformat() if expiry else ''
        badge = f'<div class="game-badge" data-new-until="{html_escape(until, quote=True)}">NEW</div>'
    elif show_badge and (game.get('is_featured') or game.get('isFeatured')):
        badge = '<div class="game-badge featured">FEATURED</div>'
    image_html = ''
    if thumbnail:
        image_html = f'<img src="{html_escape(thumbnail, quote=True)}" alt="{html_escape(title, quote=True)}" width="{THUMBNAIL_WIDTH}" height="{THUMBNAIL_HEIGHT}" loading="{"eager" if priority else "lazy"}" decoding="async" onerror="this.style.display=\'none\'; this.nextElementSibling.style.display=\'grid\';">'
    return f'''
        <a class="game-card {html_escape(extra_class)}" href="{game_url(slug)}">
            <div class="game-thumbnail">
                {badge}
                {image_html}
                <div class="thumbnail-fallback" style="{'display:none;' if thumbnail else ''}">{html_escape(get_fallback_label(title))}</div>
                <div class="game-info">
                    <h3 class="game-title">{html_escape(title)}</h3>
                </div>
            </div>
        </a>
    '''

def render_catalog_links(games):
    links = []
    for game in games:
        title = clean_text(game.get('title') or 'Untitled game')
        slug = normalize_slug(game.get('slug') or game.get('id') or title)
        category = clean_text(game.get('category_name') or game.get('category') or 'Games')
        links.append(f'<li><a href="{game_url(slug)}">{html_escape(title)}</a><span>{html_escape(category)}</span></li>')
    return "\n".join(links)

def category_icon(category):
    return {
        "Action": "✹",
        "Adventure": "♣",
        "Arcade": "◆",
        "Puzzle": "✚",
        "Match & Merge": "◈",
        "Mahjong & Card": "▣",
        "Word & Trivia": "?",
        "Racing": "⚑",
        "Driving": "◇",
        "Sports": "●",
        "Soccer": "◒",
        "Basketball": "○",
        "Shooter": "◎",
        "Sniper": "⌖",
        "Horror": "◐",
        "Survival": "▲",
        "Parkour": "↗",
        "Obby": "▵",
        "Platformer": "▴",
        "Runner": "▶",
        "Simulation": "▤",
        "Management": "▦",
        "Idle & Clicker": "✦",
        "Cooking": "◍",
        "Dress Up": "✧",
        "Beauty": "✺",
        "Two Player": "Ⅱ",
        "Multiplayer": "◌",
        "io Games": "io",
        "Strategy": "♟",
        "Tower Defense": "▰",
        "Casual": "☼",
    }.get(category, "●")

def render_rail_links(active_category=None, categories=None):
    categories = categories or RAIL_CATEGORIES
    links = []
    for category in categories:
        active = ' aria-current="page"' if active_category == category else ''
        icon = category_icon(category)
        links.append(f'<li><a href="{category_url(category)}"{active}><span class="rail-icon">{icon}</span>{html_escape(category)}</a></li>')
    return "\n".join(links)

def build_game_faq(title, category_name, controls, iframe_url=None, guide=None, game_data=None):
    guide = guide or {}
    game_data = game_data or {}
    control_text = " ".join(clean_text(v) if clean_text(k).lower() == 'controls' else f"{clean_text(k)}: {clean_text(v)}" for k, v in (controls or {}).items())
    summary_answer = build_original_summary(
        title,
        category_name,
        game_data.get('standardized_tags') or [],
        0,
        0,
        guide,
        game_data.get('description'),
        game_data.get('long_description'),
    )
    questions = [
        (f"What is {title}?", summary_answer),
    ]
    if guide.get('how_to') and game_data.get('content_status') != 'needs_review':
        questions.append((f"How do I play {title}?", guide['how_to']))
    if control_text:
        questions.append((f"How do I control {title}?", f"{control_text.rstrip('.')}. Controls can vary by device, so check the in-game prompts too."))
    else:
        questions.append((f"Are the controls for {title} confirmed?", "The source controls are awaiting confirmation. Follow the provider's current instructions; a keyboard, mouse, or touch control has not been independently confirmed for this listing."))
    if game_data.get('supported_devices'):
        questions.append((f"Which devices does {title} support?", f"The source lists {', '.join(game_data['supported_devices'])} browser support for this build. Check the controls above before starting."))
    else:
        questions.append((f"Which devices does {title} support?", "Device support has not been confirmed from the source listing. Check the provider's current requirements before playing."))
    questions.extend((item['question'], item['answer']) for item in guide.get('faq', []))
    return questions

def render_faq_html(faq_items):
    items = []
    for question, answer in faq_items:
        items.append(f'''
            <details class="faq-item">
                <summary>{html_escape(question)}</summary>
                <p>{html_escape(answer)}</p>
            </details>
        ''')
    return "\n".join(items)

def build_game_content(title, description, long_description, category_name, tags, controls, iframe_url, rating=0, total_plays=0, guide=None, supported_devices=None):
    guide = guide or {}
    original_summary = build_original_summary(
        title, category_name, tags, rating, total_plays, guide, description, long_description
    )
    rich_long = clean_source_description(long_description)
    if guide.get('summary'):
        base_description = guide['summary']
    elif rich_long and len(rich_long) > len(original_summary) + 40:
        base_description = trim_sentence(rich_long, 620)
    else:
        base_description = original_summary
    how_to = (
        f"Press Play, wait for the embedded game area to finish loading, then use the first attempt to confirm movement, camera, menu, and restart behavior. "
        f"For {category_name.lower()} games, the fastest way to improve is to learn the failure point, restart quickly, and change one decision at a time."
    )
    controls_text = ""
    if controls:
        controls_text = " ".join((clean_text(value) if clean_text(key).lower() == 'controls' else f"{clean_text(key)}: {clean_text(value)}").rstrip('.') + '.' for key, value in controls.items())
    else:
        controls_text = "Controls have not been confirmed from the source listing. Check the provider's current instructions before playing."
    tips = [
        build_mode_notes(title, category_name, tags),
        "Use fullscreen or a wider browser window when the game needs precise movement, camera control, or small UI targets.",
        f"Try related {category_name.lower()} games if you want a similar feel with a different challenge.",
    ]
    if guide:
        how_to = guide.get('how_to') or how_to
        tips = guide.get('tips') or tips
    compatibility = build_compatibility_notes(title, iframe_url, supported_devices)
    loading_help = build_loading_help(title)
    rights_notice = build_rights_notice(title, iframe_url)
    seo_description = truncate(original_summary, 155)
    return base_description, how_to, controls_text, tips, compatibility, loading_help, rights_notice, seo_description

def source_name(game):
    source = game.get('source')
    if source == 'crazygames':
        return 'CrazyGames'
    if source == 'minigame':
        return 'Minigame'
    host = urlparse(game.get('game_url') or '').hostname or ''
    return 'OnlineGames.io' if host.endswith('onlinegames.io') else host.removeprefix('www.')

def game_facts(game):
    facts = [
        ('Game name', clean_text(game.get('title'))),
        ('Category', clean_text(game.get('category_name'))),
        ('Play style', 'Browser game'),
        ('Devices', ', '.join(game['supported_devices']) if game.get('supported_devices') else 'Not confirmed from the source listing'),
        ('Download required', 'No separate app required'),
        ('Price', 'Free browser access'),
    ]
    if game.get('developer'):
        facts.append(('Developer', clean_text(game['developer'])))
    if game.get('source_published_at'):
        facts.append(('Source listing date', clean_text(game['source_published_at'])[:10]))
    if source_name(game):
        facts.append(('Listing source', source_name(game)))
    account = game.get('account_required', game_guide(game).get('account_required'))
    if account is True:
        facts.append(('Account', 'Required by the game provider'))
    elif account is False:
        facts.append(('Account', 'The source states no account is required'))
    else:
        facts.append(('Account', 'Not confirmed; requirements depend on the provider'))
    if not game.get('controls'):
        facts.append(('Controls', 'Awaiting source confirmation'))
    if game.get('content_status') == 'needs_review':
        facts.append(('Listing notes', 'Source instructions awaiting confirmation'))
    return facts

def build_game_jsonld(game, tags, faq_items, seo_description=None):
    title = clean_text(game.get('title'))
    slug = normalize_slug(game.get('slug'))
    description = truncate(seo_description or game.get('description') or f"{title} browser game notes on BTW game.", 220)
    image = site_absolute_url(game.get('thumbnail_url') or '')
    category_name = clean_text(game.get('category_name') or 'Games')
    scripts = [
        {
            "@context": "https://schema.org",
            "@type": "VideoGame",
            "@id": f"{game_full_url(slug)}#game",
            "name": title,
            "description": description,
            "url": game_full_url(slug),
            "image": image,
            "genre": category_name,
            "keywords": tags,
            "gamePlatform": "Web Browser",
            "applicationCategory": "GameApplication",
            "isAccessibleForFree": True,
            "inLanguage": "en",
            "audience": {
                "@type": "Audience",
                "audienceType": "Casual players"
            },
            "offers": {
                "@type": "Offer",
                "price": "0",
                "priceCurrency": "USD",
                "availability": "https://schema.org/InStock"
            },
            "mainEntityOfPage": {"@id": f"{game_full_url(slug)}#webpage"},
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_URL}/"},
                {"@type": "ListItem", "position": 2, "name": "Games", "item": f"{SITE_URL}/games"},
                {"@type": "ListItem", "position": 3, "name": category_name, "item": category_full_url(category_name)},
                {"@type": "ListItem", "position": 4, "name": title, "item": game_full_url(slug)}
            ]
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": question,
                    "acceptedAnswer": {"@type": "Answer", "text": answer}
                }
                for question, answer in faq_items
            ]
        }
    ]
    if game.get('supported_devices'):
        scripts[0]['availableOnDevice'] = game['supported_devices']
    if game.get('operating_system'):
        scripts[0]['operatingSystem'] = game['operating_system']
    source_url = game_guide(game).get('source_url') or game.get('game_url')
    page_schema = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "@id": f"{game_full_url(slug)}#webpage",
        "url": game_full_url(slug),
        "name": build_unique_page_title(title, category_name, slug),
        "description": description,
        "inLanguage": "en",
        "mainEntity": {"@id": f"{game_full_url(slug)}#game"},
        "publisher": {"@id": f"{SITE_URL}/#organization"},
        "primaryImageOfPage": {"@type": "ImageObject", "url": image},
    }
    if source_url and urlparse(source_url).scheme in {'https', 'http'}:
        page_schema['citation'] = {"@type": "WebPage", "url": source_url, "name": f"{title} source listing"}
    if game.get('content_modified_at'):
        page_schema['dateModified'] = game['content_modified_at']
    scripts.append(page_schema)
    return "\n".join(jsonld_script(script) for script in scripts)

def render_brand_mark():
    return f'''
            <a href="/" class="brand-mark" aria-label="BTW game home">
                <img class="brand-icon" src="{BRAND_MARK}" width="38" height="38" alt="" aria-hidden="true" decoding="async">
                <span class="brand-word"><span class="brand-name">BTW game</span><span class="brand-tagline">By the way, play!</span></span>
            </a>
    '''

def render_header(active=""):
    return f'''
    <header class="site-header">
        <nav class="site-nav container" aria-label="Primary navigation">
            {render_brand_mark()}
            <div class="nav-search" role="search">
                <form onsubmit="event.preventDefault(); navSearchGames();">
                    <input type="search" class="search-bar" placeholder="Search games..." id="navSearchInput" autocomplete="off">
                    <button class="search-btn compact" type="submit">Search</button>
                </form>
            </div>
            <button class="mobile-menu" type="button" onclick="toggleMenu()" aria-label="Open navigation" aria-controls="navLinks">
                <span></span><span></span><span></span>
            </button>
            <ul class="nav-links" id="navLinks">
                <li><a href="/"{' aria-current="page"' if active == 'home' else ''}>Home</a></li>
                <li><a href="/games"{' aria-current="page"' if active == 'games' else ''}>All games</a></li>
                <li><a href="/best/free-online-games"{' aria-current="page"' if active == 'best' else ''}>Best games</a></li>
                <li><a href="/best/unblocked-games"{' aria-current="page"' if active == 'unblocked' else ''}>Unblocked</a></li>
                <li><a href="/games?filter=new">New</a></li>
            </ul>
        </nav>
    </header>
    '''

def render_footer():
    return '''
    <footer class="site-footer">
        <div class="footer-content container">
            <p>&copy; 2026 BTW game. All rights reserved.</p>
            <ul class="footer-links">
                <li><a href="/">Home</a></li>
                <li><a href="/games">All games</a></li>
                <li><a href="/best/free-online-games">Best games</a></li>
                <li><a href="/best/unblocked-games">Unblocked</a></li>
                <li><a href="/best/browser-games-for-school">School games</a></li>
                <li><a href="/best/quick-games">Quick games</a></li>
                <li><a href="/best/mobile-browser-games">Mobile games</a></li>
                <li><a href="/best/no-download-games">No-download</a></li>
                <li><a href="/best/two-player-games">Two player</a></li>
                <li><a href="/best/io-games">.io games</a></li>
                <li><a href="/about">About</a></li>
                <li><a href="/editorial-policy">Editorial policy</a></li>
                <li><a href="/contact">Contact</a></li>
                <li><a href="/privacy">Privacy</a></li>
                <li><a href="/terms">Terms</a></li>
            </ul>
        </div>
    </footer>
    '''

def render_nav_script():
    return '''
    <script>
        function toggleMenu() {
            document.getElementById('navLinks').classList.toggle('active');
        }
        function navSearchGames() {
            const query = document.getElementById('navSearchInput').value.trim();
            window.location.href = query ? `/games?search=${encodeURIComponent(query)}` : '/games';
        }
    </script>
    '''

def render_ga_head_snippet():
    return '''<script>
        (function() {
            var host = (window.location && window.location.hostname || '').toLowerCase();
            if (host !== 'btwgame.com' && host !== 'www.btwgame.com') {
                window['ga-disable-G-SM7PBYVK97'] = true;
                return;
            }
            window.dataLayer = window.dataLayer || [];
            window.gtag = function() { window.dataLayer.push(arguments); };
            window.gtag('js', new Date());
            window.gtag('config', 'G-SM7PBYVK97');
            var s = document.createElement('script');
            s.async = true;
            s.src = 'https://www.googletagmanager.com/gtag/js?id=G-SM7PBYVK97';
            document.head.appendChild(s);
        })();
    </script>'''

def render_head(title, description, canonical_path, og_image=SOCIAL_IMAGE, extra_jsonld=None):
    canonical = f"{SITE_URL}{canonical_path}"
    image = og_image or SOCIAL_IMAGE
    jsonld = extra_jsonld or ""
    return f'''<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    {render_site_icons()}
    {render_discovery_links()}
    <meta name="description" content="{html_escape(truncate(description, 160), quote=True)}">
    <meta name="keywords" content="free online games, browser games, BTW game, no download games, instant play games">
    <meta name="author" content="BTW game">
    <meta property="og:title" content="{html_escape(title, quote=True)}">
    <meta property="og:description" content="{html_escape(truncate(description, 180), quote=True)}">
    {render_social_meta(image, SOCIAL_IMAGE_ALT)}
    <meta property="og:url" content="{html_escape(canonical, quote=True)}">
    <meta property="og:type" content="website">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{html_escape(title, quote=True)}">
    <meta name="twitter:description" content="{html_escape(truncate(description, 180), quote=True)}">
    <link rel="canonical" href="{html_escape(canonical, quote=True)}">
    <link rel="stylesheet" href="/assets/css/site.css">
    <script src="/assets/js/catalog-status.js" defer></script>
    <script src="/assets/js/analytics.js" defer></script>
    {render_ga_head_snippet()}
    <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8930741225505243" crossorigin="anonymous"></script>
    {jsonld}
    <title>{html_escape(title)}</title>
</head>'''

def jsonld_script(data):
    encoded = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    return f'<script type="application/ld+json">{encoded}</script>'

def site_entity_jsonld():
    website_jsonld = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": f"{SITE_URL}/#website",
        "name": SITE_NAME,
        "alternateName": ["BTW game", "btw game", "By the way, play!"],
        "url": f"{SITE_URL}/",
        "description": "BTW game is a free browser game catalog for quick, casual play.",
        "publisher": {"@id": f"{SITE_URL}/#organization"},
        "potentialAction": {
            "@type": "SearchAction",
            "target": f"{SITE_URL}/games?search={{search_term_string}}",
            "query-input": "required name=search_term_string"
        }
    }
    organization_jsonld = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": f"{SITE_URL}/#organization",
        "name": SITE_NAME,
        "alternateName": ["BTW game", "btw game"],
        "slogan": "By the way, play!",
        "url": SITE_URL,
        "logo": SITE_IMAGE,
        "description": "BTW game helps casual players find fast, free browser games for short breaks."
    }
    return jsonld_script(website_jsonld) + "\n" + jsonld_script(organization_jsonld)

def render_home_grid_balance_script():
    return '<script src="/assets/js/home-grid.js" defer></script>'


def render_side_rail(active_category=None, categories=None):
    return f'''
        <aside class="side-rail" aria-label="Explore BTW game">
            <section class="rail-panel">
                <h2 class="rail-title">Explore</h2>
                <ul class="rail-links">
                    <li><a href="/"><span class="rail-icon">⌂</span>Home</a></li>
                    <li><a href="/games"><span class="rail-icon">▦</span>All games</a></li>
                    <li><a href="/best/free-online-games"><span class="rail-icon">★</span>Best games</a></li>
                    <li><a href="/best/unblocked-games"><span class="rail-icon">✓</span>Unblocked</a></li>
                    <li><a href="/games?filter=new"><span class="rail-icon">✦</span>New games</a></li>
                    <li><a href="/games?filter=featured"><span class="rail-icon">◆</span>Featured</a></li>
                </ul>
            </section>
            <section class="rail-panel">
                <h2 class="rail-title">Categories</h2>
                <ul class="rail-links">
                    {render_rail_links(active_category, categories)}
                </ul>
            </section>
        </aside>
    '''

def breadcrumb_jsonld(items):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": index + 1,
                "name": name,
                "item": item_url,
            }
            for index, (name, item_url) in enumerate(items)
        ],
    }

def collection_jsonld(name, description, url, games, faq_items=None, breadcrumbs=None):
    scripts = [
        {
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "@id": f"{url}#webpage",
            "name": name,
            "description": description,
            "url": url,
            "inLanguage": "en",
            "isPartOf": {"@id": f"{SITE_URL}/#website"},
            "publisher": {"@id": f"{SITE_URL}/#organization"},
        },
        {
            "@context": "https://schema.org",
            "@type": "ItemList",
            "name": name,
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": index + 1,
                    "url": game_full_url(normalize_slug(game.get('slug'))),
                    "name": clean_text(game.get('title'))
                }
                for index, game in enumerate(games[:100])
            ]
        }
    ]
    if breadcrumbs:
        scripts.append(breadcrumb_jsonld(breadcrumbs))
    if faq_items:
        scripts.append({
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": question,
                    "acceptedAnswer": {"@type": "Answer", "text": answer}
                }
                for question, answer in faq_items
            ]
        })
    return "\n".join(jsonld_script(script) for script in scripts)

def render_category_guide_html(category, games, available_categories=None):
    guide = category_guide(category)
    sections = "\n".join(
        f'<article class="guide-section"><h3>{html_escape(title)}</h3><p>{html_escape(body)}</p></article>'
        for title, body in guide["sections"]
    )
    popular_links = "\n".join(
        f'<a href="{game_url(normalize_slug(game.get("slug")))}">{html_escape(clean_text(game.get("title")))}</a>'
        for game in games[:8]
    )
    related = [item for item in (available_categories or get_all_categories(games)) if item != category][:6]
    related_links = "\n".join(
        f'<a href="{category_url(item)}">{html_escape(item)}</a>'
        for item in related
    )
    return f'''
        <section class="category-guide" aria-labelledby="categoryGuideTitle">
            <div class="category-guide-header">
                <div>
                    <h2 id="categoryGuideTitle">{html_escape(guide["title"])}</h2>
                    <p>{html_escape(guide["intro"])}</p>
                </div>
                <span class="guide-count">{len(games)} games</span>
            </div>
            <div class="guide-link-block">
                <h3>Popular games</h3>
                <div class="guide-link-list">{popular_links}</div>
            </div>
            <div class="guide-sections">{sections}</div>
            <div class="guide-related" aria-label="Related categories">{related_links}</div>
            <div class="guide-faq">
                <h2>FAQ</h2>
                <div class="faq-list">{render_faq_html(guide["faq"])}</div>
            </div>
        </section>
    '''

def render_home_category_shelf(category, category_games, index):
    if not category_games:
        return ""
    limit = 36
    cards = "\n".join(
        render_game_card(game, priority=index == 0 and card_index < 8, show_badge=False)
        for card_index, game in enumerate(category_games[:limit])
    )
    guide = category_guide(category)
    tone = ["tone-coral", "tone-yellow", "tone-violet", "tone-sky", "tone-green"][index % 5]
    return f'''
                <section class="home-category-shelf {tone}" aria-labelledby="homeCategory{index}">
                    <div class="section-header shelf-header">
                        <div>
                            <h2 class="section-title" id="homeCategory{index}">{html_escape(category)}</h2>
                            <p class="section-note">{html_escape(guide["intro"])}</p>
                        </div>
                        <a href="{category_url(category)}" class="view-all-btn">View {html_escape(category)}</a>
                    </div>
                    <div class="games-grid compact home-games-grid category-home-grid">{cards}</div>
                </section>
    '''

def render_home_geo_section():
    faq_items = [
        ("What is BTW game?", "BTW game is a free browser game catalog for quick breaks. The name means By the way, play!"),
        ("Are games on BTW game free?", "Yes. BTW game focuses on free online games that open in the browser without a download from the site."),
        ("Do I need to install anything?", "No. Open a game page and play directly in the browser when the game is available for your device."),
        ("What games are good for quick breaks?", "Puzzle, casual, racing, runner, and parkour games are good first picks because they start quickly and have short sessions."),
        ("Is BTW game suitable for kids and students?", "BTW game is designed for casual players, kids, and students, but players should follow family or school rules and choose age-appropriate games."),
    ]
    best_links = [
        (f"/best/{item['slug']}", item["title"])
        for item in BEST_PAGE_DEFINITIONS
    ]
    return f'''
                <section class="geo-answer-section content-band" aria-labelledby="homeGeoTitle">
                    <div class="category-guide-header">
                        <div>
                            <h2 id="homeGeoTitle">Free browser games for quick breaks</h2>
                            <p>BTW game means By the way, play! It is built for casual players who want fast, playful, and trustworthy browser games without extra setup.</p>
                        </div>
                    </div>
                    <div class="guide-related" aria-label="Best game guides">
                        {"".join(f'<a href="{href}">{html_escape(label)}</a>' for href, label in best_links)}
                    </div>
                    <div class="guide-faq">
                        <h2>FAQ</h2>
                        <div class="faq-list">{render_faq_html(faq_items)}</div>
                    </div>
                </section>
    '''

def generate_index_page(games):
    categories = get_all_categories(games)
    popular = sorted(games, key=catalog_popularity, reverse=True)
    new_games = sorted([game for game in games if game.get('is_new')], key=lambda game: (catalog_datetime(game.get('catalog_added_at')) or datetime(1970, 1, 1, tzinfo=timezone.utc)).timestamp(), reverse=True)
    top_games = popular[:32]
    fresh_games = new_games[:24]
    popular_cards = "\n".join(
        render_game_card(game, priority=index < 14, extra_class='spotlight-card' if index in (0, 7) else '')
        for index, game in enumerate(top_games)
    )
    new_cards = "\n".join(render_game_card(game, priority=False, show_badge=True) for game in fresh_games) or '<p class="section-note">No games added in the last 14 days. <a href="/games">Browse all games</a>.</p>'
    category_map = {
        category: sorted(
            [game for game in games if matches_category(game, category)],
            key=lambda game: game.get('total_plays') or 0,
            reverse=True
        )
        for category in categories
    }
    priority_categories = [category for category in [
        "Action", "Puzzle", "Match & Merge", "Racing", "Shooter", "Parkour",
        "Runner", "Idle & Clicker", "Beauty", "Cooking", "Sports", "Horror"
    ] if category in category_map]
    remaining_categories = [category for category in categories if category not in priority_categories]
    home_categories = (priority_categories + remaining_categories)[:HOME_CATEGORY_LIMIT]
    category_shelves = "\n".join(
        render_home_category_shelf(category, category_map.get(category, []), index)
        for index, category in enumerate(home_categories)
    )
    home_faq = [
        ("What is BTW game?", "BTW game is a free browser game catalog for quick breaks. The name means By the way, play!"),
        ("Are games on BTW game free?", "Yes. BTW game focuses on free online games that open in the browser without a download from the site."),
        ("Do I need to install anything?", "No. Open a game page and play directly in the browser when the game is available for your device."),
        ("What games are good for quick breaks?", "Puzzle, casual, racing, runner, and parkour games are good first picks because they start quickly and have short sessions."),
        ("Is BTW game suitable for kids and students?", "BTW game is designed for casual players, kids, and students, but players should follow family or school rules and choose age-appropriate games."),
    ]
    faq_jsonld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": question, "acceptedAnswer": {"@type": "Answer", "text": answer}}
            for question, answer in home_faq
        ]
    }
    extra_jsonld = site_entity_jsonld() + "\n" + jsonld_script(faq_jsonld)
    return f'''<!DOCTYPE html>
<html lang="en">
{render_head("BTW game - Play Free Online Browser Games", f"Play {len(games):,} free browser games on BTW game. Explore action, puzzle, racing, sports, and casual games with controls and play notes.", "/", SOCIAL_IMAGE, extra_jsonld)}
<body data-page-type="home">
    {render_header("home")}
    <main>
        <div class="home-layout container">
            {render_side_rail(categories=categories)}
            <div class="home-main">
                <section class="content-band game-shelf priority-shelf" aria-labelledby="popular-games-title">
                    <div class="section-header">
                        <div>
                            <h1 class="section-title" id="popular-games-title">Free Online Browser Games</h1>
                            <p class="section-note">Popular picks using available source votes, source popularity, and catalog play counts. See our <a href="/editorial-policy">selection notes</a>.</p>
                        </div>
                        <a href="/games" class="view-all-btn">View all</a>
                    </div>
                    <div class="games-grid home-games-grid" id="popularGamesGrid">{popular_cards}</div>
                </section>
                <section class="content-band game-shelf" aria-labelledby="new-games-title">
                    <div class="section-header">
                        <div>
                            <h2 class="section-title" id="new-games-title">New games</h2>
                            <p class="section-note">Added to BTW game in the last 14 days.</p>
                        </div>
                        <a href="/games?filter=new" class="view-all-btn">View new games</a>
                    </div>
                    <div class="games-grid compact home-games-grid" id="newGamesGrid" data-recent-games>{new_cards}</div>
                </section>
                {category_shelves}
                {render_home_geo_section()}
            </div>
        </div>
    </main>
    {render_footer()}
    <script src="/assets/js/api.js"></script>
    {render_nav_script()}
    {render_home_grid_balance_script()}
</body>
</html>'''

def build_catalog_index_entries(games, categories=None):
    categories = categories if categories is not None else get_all_categories(games)
    entries = []
    for game in games:
        title = clean_text(game.get('title') or 'Untitled game')
        slug = normalize_slug(game.get('slug') or game.get('id') or title)
        matched_cats = [category_slug(cat) for cat in categories if matches_category(game, cat)]
        entries.append({
            "title": title,
            "slug": slug,
            "thumbnail_url": clean_text(game.get('thumbnail_url') or game.get('thumbnail') or ''),
            "category_name": clean_text(game.get('category_name') or game.get('category') or 'Games'),
            "cats": matched_cats,
            "tags": clean_value(game.get('standardized_tags') or game.get('tags') or [])[:6],
            "rating": source_rating(game),
            "total_plays": game.get('total_plays') or 0,
            "catalog_popularity": catalog_popularity(game),
            "catalog_added_at": clean_text(game.get('catalog_added_at') or ''),
            "is_new": bool(game.get('is_new') or game.get('isNew')),
            "is_featured": bool(game.get('is_featured') or game.get('isFeatured')),
            "fallback": get_fallback_label(title),
        })
    return entries

def write_catalog_index_json(games, output_dir="static_html"):
    entries = build_catalog_index_entries(games)
    target = Path(output_dir) / "assets/data/catalog-index.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(entries, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return entries

def generate_games_page(games):
    categories = get_all_categories(games)
    initial_games = games[:INITIAL_CATALOG_CARD_COUNT]
    game_cards = "\n".join(render_game_card(game, priority=index < 8) for index, game in enumerate(initial_games))
    catalog_links = render_catalog_links(games)
    initial_entries = build_catalog_index_entries(initial_games, categories)
    catalog_json = json.dumps(initial_entries, ensure_ascii=False, separators=(',', ':')).replace("</", "<\\/")
    all_guide = {
        "title": "Free online games by category",
        "intro": "Find browser games for short breaks and casual play. Pick a category and check each game's controls, device support, and play notes.",
        "sections": [
            ("Pick by mood", "Choose action when you want fast reactions, puzzle for slower thinking, racing for speed, and casual games for an easy break."),
            ("Every game is linked", "This page includes a crawlable link to every game page so players and search engines can discover the full catalog."),
        ],
        "faq": [
            ("Are these games free to play?", "Yes. BTW game is built around free browser games that open without downloads."),
            ("Which category should I try first?", "Use Action or Parkour for movement, Puzzle for slower thinking, Racing for speed, and Cooking or Casual for lighter play."),
        ],
    }
    extra_jsonld = collection_jsonld(
        "All Games | BTW game",
        all_guide["intro"],
        f"{SITE_URL}/games",
        games,
        all_guide["faq"],
        breadcrumbs=[("Home", f"{SITE_URL}/"), ("All Games", f"{SITE_URL}/games")],
    )
    sections = "\n".join(f'<article class="guide-section"><h3>{html_escape(title)}</h3><p>{html_escape(body)}</p></article>' for title, body in all_guide["sections"])
    guide_html = f'''
        <section class="category-guide" aria-labelledby="categoryGuideTitle">
            <div class="category-guide-header">
                <div>
                    <h2 id="categoryGuideTitle">{html_escape(all_guide["title"])}</h2>
                    <p>{html_escape(all_guide["intro"])}</p>
                </div>
                <span class="guide-count">{len(games)} games</span>
            </div>
            <div class="guide-link-block"><h3>Popular games</h3><div class="guide-link-list">{"".join(f'<a href="{game_url(normalize_slug(game.get("slug")))}">{html_escape(clean_text(game.get("title")))}</a>' for game in games[:12])}</div></div>
            <div class="guide-sections">{sections}</div>
            <div class="guide-related" aria-label="Related categories">{"".join(f'<a href="{category_url(category)}">{html_escape(category)}</a>' for category in categories[:10])}</div>
            <div class="guide-faq"><h2>FAQ</h2><div class="faq-list">{render_faq_html(all_guide["faq"])}</div></div>
        </section>
    '''
    return f'''<!DOCTYPE html>
<html lang="en">
{render_head("All Games | BTW game", f"Browse {len(games):,} free browser games at BTW game. Compare game categories, controls, and play guides before choosing a game.", "/games", SOCIAL_IMAGE, extra_jsonld)}
<body data-page-type="catalog">
    {render_header("games")}
    <main class="container">
        <div class="app-layout">
            {render_side_rail(categories=categories)}
            <div>
                <section class="filters-section">
                    <div class="toolbar-row">
                        <h1 class="filters-title" id="pageTitle">All games</h1>
                        <span class="results-count" id="resultsCount">{len(games)} games found</span>
                    </div>
                    <div class="catalog-toolbar">
                        <input type="search" class="search-bar" placeholder="Search games..." id="searchInput" autocomplete="off">
                        <div class="filter-group">
                            <label class="filter-label" for="sortSelect">Sort by</label>
                            <select class="filter-select" id="sortSelect">
                                <option value="popular">Most popular</option>
                                <option value="newest">Newest first</option>
                                <option value="rating">Highest rated</option>
                                <option value="name">Name A-Z</option>
                            </select>
                        </div>
                    </div>
                </section>
                <section class="games-section">
                    <div class="games-grid" id="gamesGrid">{game_cards}</div>
                    <div class="catalog-actions">
                        <button class="load-more-btn" id="loadMoreBtn" type="button">Load more games</button>
                    </div>
                    <div class="no-results" id="noResults" style="display: none;"><h2>No games found</h2><p>Try a broader search or switch back to All games.</p></div>
                </section>
                <details class="catalog-link-index">
                    <summary>All game links ({len(games)})</summary>
                    <ul>{catalog_links}</ul>
                </details>
                {guide_html}
            </div>
        </div>
    </main>
    {render_footer()}
    <script src="/assets/js/api.js"></script>
    {render_nav_script()}
    <script type="application/json" id="catalogData">{catalog_json}</script>
    <script>
        let catalogData = JSON.parse(document.getElementById('catalogData').textContent);
        let fullCatalogLoaded = false;
        const totalCatalogCount = {len(games)};
        const gamesGrid = document.getElementById('gamesGrid');
        const searchInput = document.getElementById('searchInput');
        const sortSelect = document.getElementById('sortSelect');
        const resultsCount = document.getElementById('resultsCount');
        const noResults = document.getElementById('noResults');
        const loadMoreBtn = document.getElementById('loadMoreBtn');
        const pageSize = {CATALOG_PAGE_SIZE};
        let visibleLimit = {INITIAL_CATALOG_CARD_COUNT};
        let filteredGames = [...catalogData];

        function escapeHtml(value) {{
            return String(value || '').replace(/[&<>"']/g, char => ({{
                '&': '&amp;',
                '<': '&lt;',
                '>': '&gt;',
                '"': '&quot;',
                "'": '&#039;'
            }}[char]));
        }}

        function gameCard(game, index) {{
            const added = Date.parse(game.catalog_added_at || '');
            const recent = Number.isFinite(added) && added <= Date.now() && Date.now() - added < 14 * 86400000;
            const until = recent ? new Date(added + 14 * 86400000).toISOString() : '';
            const badge = recent ? `<div class="game-badge" data-new-until="${{until}}">NEW</div>` : (game.is_featured ? '<div class="game-badge featured">FEATURED</div>' : '');
            const image = game.thumbnail_url
                ? `<img src="${{escapeHtml(game.thumbnail_url)}}" alt="${{escapeHtml(game.title)}}" width="{THUMBNAIL_WIDTH}" height="{THUMBNAIL_HEIGHT}" loading="${{index < 8 ? 'eager' : 'lazy'}}" decoding="async" onerror="this.style.display='none'; this.nextElementSibling.style.display='grid';">`
                : '';
            return `
                <a class="game-card" href="/games/${{escapeHtml(game.slug)}}">
                    <div class="game-thumbnail">
                        ${{badge}}
                        ${{image}}
                        <div class="thumbnail-fallback" style="${{game.thumbnail_url ? 'display:none;' : ''}}">${{escapeHtml(game.fallback || 'PLAY')}}</div>
                        <div class="game-info"><h3 class="game-title">${{escapeHtml(game.title)}}</h3></div>
                    </div>
                </a>`;
        }}

        function sortGames(games) {{
            const sort = sortSelect.value;
            return [...games].sort((a, b) => {{
                if (sort === 'newest') return new Date(b.catalog_added_at || 0) - new Date(a.catalog_added_at || 0);
                if (sort === 'rating') return (b.rating || 0) - (a.rating || 0);
                if (sort === 'name') return (a.title || '').localeCompare(b.title || '');
                return (b.catalog_popularity || 0) - (a.catalog_popularity || 0);
            }});
        }}

        function applyCatalogFilters(resetLimit = true) {{
            const query = searchInput.value.trim().toLowerCase();
            const mode = new URLSearchParams(window.location.search).get('filter');
            if (resetLimit) visibleLimit = pageSize;
            filteredGames = catalogData.filter(game => {{
                if (mode === 'new') {{
                    const added = Date.parse(game.catalog_added_at || '');
                    if (!Number.isFinite(added) || added > Date.now() || Date.now() - added >= 14 * 86400000) return false;
                }}
                if (mode === 'featured' && !game.is_featured) return false;
                if (!query) return true;
                return [game.title, game.category_name, ...(game.tags || [])]
                    .filter(Boolean)
                    .join(' ')
                    .toLowerCase()
                    .includes(query);
            }});
            filteredGames = sortGames(filteredGames);
            renderCatalog();
        }}

        function renderCatalog() {{
            const visibleGames = filteredGames.slice(0, visibleLimit);
            gamesGrid.innerHTML = visibleGames.map(gameCard).join('');
            const isDefaultView = !fullCatalogLoaded && !searchInput.value.trim() && !new URLSearchParams(window.location.search).get('filter');
            const displayCount = isDefaultView ? totalCatalogCount : filteredGames.length;
            resultsCount.textContent = `${{displayCount}} games found`;
            noResults.style.display = filteredGames.length ? 'none' : 'block';
            loadMoreBtn.hidden = visibleLimit >= displayCount;
        }}

        async function loadFullCatalog() {{
            if (fullCatalogLoaded) return;
            try {{
                const response = await fetch('/assets/data/catalog-index.json');
                if (!response.ok) return;
                const entries = await response.json();
                if (Array.isArray(entries) && entries.length) {{
                    catalogData = entries;
                    fullCatalogLoaded = true;
                    applyCatalogFilters(false);
                }}
            }} catch (error) {{
                // Keep initial catalog slice when offline.
            }}
        }}

        loadMoreBtn.addEventListener('click', async function() {{
            if (!fullCatalogLoaded) await loadFullCatalog();
            visibleLimit += pageSize;
            renderCatalog();
        }});
        searchInput.addEventListener('input', () => {{
            loadFullCatalog();
            applyCatalogFilters(true);
        }});
        sortSelect.addEventListener('change', () => {{
            loadFullCatalog();
            applyCatalogFilters(true);
        }});
        document.addEventListener('catalog-status-changed', () => applyCatalogFilters(false));

        const initialSearch = new URLSearchParams(window.location.search).get('search');
        const initialMode = new URLSearchParams(window.location.search).get('filter');
        if (initialMode === 'new') {{
            document.getElementById('pageTitle').textContent = 'New games · last 14 days';
            sortSelect.value = 'newest';
        }}
        if (initialMode === 'featured') document.getElementById('pageTitle').textContent = 'Featured games';
        if (initialSearch) {{
            searchInput.value = initialSearch;
        }}
        if (initialSearch || initialMode) {{
            applyCatalogFilters(true);
        }}
        loadFullCatalog();
    </script>
</body>
</html>'''

def generate_category_page(category, games):
    guide = category_guide(category)
    category_games = [game for game in games if matches_category(game, category)]
    if not category_games:
        return None
    category_games = sorted(category_games, key=catalog_popularity, reverse=True)
    initial_games = category_games[:CATEGORY_INITIAL_CARD_COUNT]
    has_more = len(category_games) > CATEGORY_INITIAL_CARD_COUNT
    cards = "\n".join(render_game_card(game, priority=index < 18) for index, game in enumerate(initial_games))
    cat_slug = category_slug(category)
    title = f"{guide['title']} | BTW game"
    description = guide["intro"]
    if len(description) < 130:
        for suffix in (
            f" Play {len(category_games)} free {category.lower()} games online on BTW game with no downloads.",
            f" Play {len(category_games)} free {category.lower()} browser games on BTW game.",
            f" Play {len(category_games)} free browser games on BTW game.",
            " Play free online on BTW game.",
        ):
            if len(description) + len(suffix) <= 160:
                description = description + suffix
                break
    extra_jsonld = collection_jsonld(
        title,
        description,
        category_full_url(category),
        category_games,
        guide["faq"],
        breadcrumbs=[
            ("Home", f"{SITE_URL}/"),
            ("All Games", f"{SITE_URL}/games"),
            (category, category_full_url(category)),
        ],
    )
    categories = get_all_categories(games)
    load_more_html = f'''
                    <div class="catalog-actions">
                        <button class="load-more-btn" id="categoryLoadMoreBtn" type="button">Load more {html_escape(category)} games</button>
                    </div>''' if has_more else ''
    link_index_html = f'''
                <details class="catalog-link-index">
                    <summary>All {html_escape(category)} game links ({len(category_games)})</summary>
                    <ul>{render_catalog_links(category_games)}</ul>
                </details>''' if has_more else ''
    category_script = f'''
    <script>
        (function() {{
            const btn = document.getElementById('categoryLoadMoreBtn');
            const grid = document.getElementById('categoryGamesGrid');
            if (!btn || !grid) return;
            const categorySlug = {json.dumps(cat_slug)};
            const pageSize = {CATALOG_PAGE_SIZE};
            let visible = {len(initial_games)};
            let allCategoryGames = null;
            function esc(v) {{
                return String(v || '').replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#039;'}}[c]));
            }}
            function cardHtml(g) {{
                const img = g.thumbnail_url
                    ? `<img src="${{esc(g.thumbnail_url)}}" alt="${{esc(g.title)}}" width="{THUMBNAIL_WIDTH}" height="{THUMBNAIL_HEIGHT}" loading="lazy" decoding="async" onerror="this.style.display='none'; this.nextElementSibling.style.display='grid';">`
                    : '';
                return `<a class="game-card" href="/games/${{esc(g.slug)}}"><div class="game-thumbnail">${{img}}<div class="thumbnail-fallback" style="${{g.thumbnail_url ? 'display:none;' : ''}}">${{esc(g.fallback || 'PLAY')}}</div><div class="game-info"><h3 class="game-title">${{esc(g.title)}}</h3></div></div></a>`;
            }}
            btn.addEventListener('click', async function() {{
                if (!allCategoryGames) {{
                    const res = await fetch('/assets/data/catalog-index.json');
                    if (!res.ok) return;
                    const data = await res.json();
                    allCategoryGames = data.filter(g => Array.isArray(g.cats) && g.cats.includes(categorySlug));
                }}
                const nextSlice = allCategoryGames.slice(visible, visible + pageSize);
                if (nextSlice.length) {{
                    grid.insertAdjacentHTML('beforeend', nextSlice.map(cardHtml).join(''));
                    visible += nextSlice.length;
                }}
                if (visible >= allCategoryGames.length) btn.hidden = true;
            }});
        }})();
    </script>''' if has_more else ''
    return f'''<!DOCTYPE html>
<html lang="en">
{render_head(title, description, category_url(category), SOCIAL_IMAGE, extra_jsonld)}
<body data-page-type="category" data-category-slug="{html_escape(cat_slug, quote=True)}">
    {render_header("games")}
    <main class="container">
        <div class="app-layout">
            {render_side_rail(category, categories)}
            <div>
                <section class="list-page-header">
                    <h1 class="filters-title">{html_escape(guide["title"])}</h1>
                    <span class="results-count">{len(category_games)} games found</span>
                </section>
                <section class="games-section">
                    <div class="games-grid" id="categoryGamesGrid">{cards}</div>
                    {load_more_html}
                </section>
                {link_index_html}
                {render_category_guide_html(category, category_games, categories)}
            </div>
        </div>
    </main>
    {render_footer()}
    {render_nav_script()}
    {category_script}
</body>
</html>'''

def select_best_games(games, definition):
    selector_categories = definition.get("selectors", {}).get("categories", [])
    selected = [
        game for game in games
        if any(matches_category(game, category) for category in selector_categories)
    ]
    selected = sorted(selected, key=catalog_popularity, reverse=True)
    if len(selected) < 24:
        seen = {normalize_slug(game.get('slug')) for game in selected}
        for game in sorted(games, key=catalog_popularity, reverse=True):
            slug = normalize_slug(game.get('slug'))
            if slug not in seen:
                selected.append(game)
                seen.add(slug)
            if len(selected) >= 36:
                break
    return selected[:36]

def generate_best_page(definition, games):
    selected_games = select_best_games(games, definition)
    cards = "\n".join(render_game_card(game, priority=index < 12) for index, game in enumerate(selected_games))
    sections = "\n".join(
        f'<article class="guide-section"><h2>{html_escape(title)}</h2><p>{html_escape(body)}</p></article>'
        for title, body in definition["sections"]
    )
    faq_html = render_faq_html(definition["faq"])
    related_links = "\n".join(
        f'<a href="/best/{html_escape(item["slug"])}">{html_escape(item["title"])}</a>'
        for item in BEST_PAGE_DEFINITIONS
        if item["slug"] != definition["slug"]
    )
    canonical_path = f'/best/{definition["slug"]}'
    active_nav = "unblocked" if definition["slug"] == "unblocked-games" else "best"
    extra_jsonld = collection_jsonld(
        f'{definition["title"]} | BTW game',
        definition["description"],
        f'{SITE_URL}{canonical_path}',
        selected_games,
        definition["faq"],
        breadcrumbs=[
            ("Home", f"{SITE_URL}/"),
            ("Best Games", f"{SITE_URL}/best/free-online-games"),
            (definition["title"], f"{SITE_URL}{canonical_path}"),
        ] if definition["slug"] != "free-online-games" else [
            ("Home", f"{SITE_URL}/"),
            ("Best Games", f"{SITE_URL}{canonical_path}"),
        ],
    )
    return f'''<!DOCTYPE html>
<html lang="en">
{render_head(f'{definition["title"]} | BTW game', definition["description"], canonical_path, SOCIAL_IMAGE, extra_jsonld)}
<body data-page-type="best" data-guide-slug="{html_escape(definition['slug'], quote=True)}">
    {render_header(active_nav)}
    <main class="container">
        <div class="app-layout">
            {render_side_rail(categories=get_all_categories(games))}
            <div>
                <section class="list-page-header geo-page-header">
                    <div>
                        <p class="eyebrow">Best games guide</p>
                        <h1 class="filters-title">{html_escape(definition["h1"])}</h1>
                        <p class="section-note">{html_escape(definition["intro"])}</p>
                    </div>
                    <span class="results-count">{len(selected_games)} picks</span>
                </section>
                <section class="games-section">
                    <div class="games-grid">{cards}</div>
                </section>
                <section class="category-guide geo-guide" aria-labelledby="bestGuideTitle">
                    <div class="category-guide-header">
                        <div>
                            <h2 id="bestGuideTitle">How this guide helps</h2>
                            <p>{html_escape(definition["description"])}</p>
                        </div>
                    </div>
                    <div class="guide-sections">{sections}</div>
                    <div class="guide-related" aria-label="Related best game guides">{related_links}</div>
                    <div class="guide-faq"><h2>FAQ</h2><div class="faq-list">{faq_html}</div></div>
                </section>
            </div>
        </div>
    </main>
    {render_footer()}
    {render_nav_script()}
</body>
</html>'''

def render_plain_content_page(slug, title, description, sections, faq_items=None):
    canonical_path = f"/{slug}"
    article_jsonld = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "@id": f"{SITE_URL}{canonical_path}#webpage",
        "name": f"{title} | BTW game",
        "description": description,
        "url": f"{SITE_URL}{canonical_path}",
        "inLanguage": "en",
        "isPartOf": {"@id": f"{SITE_URL}/#website"},
        "publisher": {"@id": f"{SITE_URL}/#organization"}
    }
    jsonld = jsonld_script(article_jsonld) + "\n" + jsonld_script(
        breadcrumb_jsonld([("Home", f"{SITE_URL}/"), (title, f"{SITE_URL}{canonical_path}")])
    )
    if faq_items:
        jsonld += "\n" + jsonld_script({
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": question, "acceptedAnswer": {"@type": "Answer", "text": answer}}
                for question, answer in faq_items
            ]
        })
    section_html = "\n".join(
        f'<section class="content-page-section"><h2>{html_escape(heading)}</h2><p>{html_escape(body)}</p></section>'
        for heading, body in sections
    )
    faq_html = f'<section class="content-page-section"><h2>FAQ</h2><div class="faq-list">{render_faq_html(faq_items)}</div></section>' if faq_items else ''
    return f'''<!DOCTYPE html>
<html lang="en">
{render_head(f'{title} | BTW game', description, canonical_path, SOCIAL_IMAGE, jsonld)}
<body data-page-type="trust">
    {render_header("")}
    <main class="container">
        <article class="content-page">
            <p class="eyebrow">BTW game</p>
            <h1>{html_escape(title)}</h1>
            <p class="content-page-lede">{html_escape(description)}</p>
            {section_html}
            {faq_html}
        </article>
    </main>
    {render_footer()}
    {render_nav_script()}
</body>
</html>'''

TRUST_PAGE_DEFINITIONS = [
    (
        "about",
        "About BTW game",
        "BTW game means By the way, play! Discover how our free HTML5 browser-game catalog helps casual players find fast, no-download games for quick breaks.",
        [
            ("What BTW game is", "BTW game is a curated browser-game catalog for casual players, kids, and students who want quick sessions without extra setup."),
            ("What we value", "The site is designed to feel fast, playful, and trustworthy, without casino styling, dark patterns, or unnecessary barriers."),
            ("How to use it", "Open a category, choose a game card, and play in the browser. Use the best-games guides when you want a faster recommendation."),
        ],
        [
            ("What does BTW game mean?", "BTW game means By the way, play! It describes short, casual play that fits between other moments."),
            ("Are games free?", "BTW game focuses on free browser games that can be opened from the site."),
        ],
    ),
    (
        "contact",
        "Contact BTW game",
        "Contact BTW game to report broken HTML5 games, submit catalog feedback, ask publisher or embed questions, or raise game content concerns.",
        [
            ("Site feedback", "Use this page as the contact reference for reporting broken games, incorrect thumbnails, category issues, or page quality problems."),
            ("Content concerns", "If a game listing appears inaccurate or inappropriate, include the game URL and a short description of the issue."),
            ("Publisher questions", "For game ownership or embed concerns, include the original game title, source URL, and the BTW game page URL."),
        ],
        [
            ("What should I include in a report?", "Include the page URL, game title, device, browser, and a short description of the problem."),
        ],
    ),
    (
        "privacy",
        "Privacy Policy",
        "Read the BTW game Privacy Policy covering analytics, advertising, third-party HTML5 game embeds, and our account-free browser gaming catalog.",
        [
            ("Analytics and ads", "The site may use analytics and advertising scripts to understand traffic, improve pages, and support free access."),
            ("Game embeds", "Some games may load from third-party providers. Those providers can have their own privacy practices."),
            ("Data minimization", "BTW game is designed for browsing and playing games, not for collecting unnecessary account information."),
        ],
        [
            ("Do I need an account?", "No. BTW game does not require an account to browse the catalog."),
        ],
    ),
    (
        "terms",
        "Terms of Use",
        "Review the BTW game Terms of Use for browsing and playing free HTML5 online games, third-party game embeds, and catalog update policies.",
        [
            ("Use of the site", "Use BTW game for lawful, personal browsing and gameplay. Follow school, family, and local rules about when games are appropriate."),
            ("Third-party games", "Game content can be provided by third-party sources. Availability, controls, and compatibility can vary by game."),
            ("Changes", "The catalog, categories, thumbnails, and links may change as the site is improved."),
        ],
        [
            ("Are all games guaranteed to work?", "No. Browser, device, network, or third-party source changes can affect individual games."),
        ],
    ),
    (
        "editorial-policy",
        "Editorial Policy",
        "Learn how BTW game curates, categorizes, fact-checks controls, and verifies free browser games with transparent editorial standards and source notes.",
        [
            ("How games are organized", "Games are grouped by category, tags, title, description, controls, and observed catalog patterns."),
            ("How recommendations are made", "Catalog ordering uses available source votes, provider popularity, and legacy catalog play counts. These measures vary by provider and are not a directly comparable count of people playing on BTW game. Selection does not mean that every game has been fully play-tested."),
            ("What NEW means", "NEW identifies games first added to the BTW game catalog within the last 14 days. A source release date, a metadata refresh, or a build does not reset that window."),
            ("What our checks mean", "Source checks compare listing facts and instructions with the provider. Editorial review and player checks are separate records. A successful iframe response does not prove that the entire game, login, saving, or advertising works."),
            ("Accuracy standards", "Game pages avoid invented ratings and avoid claiming specific mechanics unless they are present in the source data or game description."),
        ],
        [
            ("Why can a category change?", "Categories can change when game data is cleaned or when a better fit is found for browsing and discovery."),
            ("Do you invent ratings?", "No. If reliable rating data is not available, the site avoids adding fake aggregate ratings."),
        ],
    ),
]


def generate_trust_pages():
    pages = {
        slug: render_plain_content_page(slug, title, description, sections, faq_items)
        for slug, title, description, sections, faq_items in TRUST_PAGE_DEFINITIONS
    }
    for slug, html in pages.items():
        write_html_file(f"static_html/{slug}.html", html)
    return list(pages.keys())

def generate_best_pages(games):
    os.makedirs("static_html/best", exist_ok=True)
    generated = []
    for definition in BEST_PAGE_DEFINITIONS:
        html = generate_best_page(definition, games)
        write_html_file(f"static_html/best/{definition['slug']}.html", html)
        generated.append(definition["slug"])
    return generated

def write_cf_headers(output_dir="static_html"):
    headers_content = """/*
  Link: </llms.txt>; rel="alternate"; type="text/markdown", </sitemap.xml>; rel="sitemap"

/llms.txt
  Content-Type: text/markdown; charset=utf-8
  Cache-Control: public, max-age=3600

/llms-full.txt
  Content-Type: text/markdown; charset=utf-8
  Cache-Control: public, max-age=3600

/site.webmanifest
  Content-Type: application/manifest+json; charset=utf-8
  Cache-Control: public, max-age=86400

/md/*
  Content-Type: text/markdown; charset=utf-8
  Cache-Control: public, max-age=3600
  X-Robots-Tag: noindex, follow

/404
  X-Robots-Tag: noindex, follow
  Cache-Control: no-store

/404.html
  X-Robots-Tag: noindex, follow
  Cache-Control: no-store

/assets/thumbnails/*
  Cache-Control: public, max-age=2592000, immutable

/assets/icons/*
  Cache-Control: public, max-age=604800

/assets/images/*
  Cache-Control: public, max-age=604800

/assets/css/*
  Cache-Control: public, max-age=86400

/assets/js/*
  Cache-Control: public, max-age=86400

/assets/data/*
  Cache-Control: public, max-age=3600
"""
    target = Path(output_dir) / "_headers"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(headers_content, encoding="utf-8")

def generate_llms_txt(games, output_dir="static_html"):
    categories = get_all_categories(games)
    popular = sorted(games, key=catalog_popularity, reverse=True)
    lines = [
        "# BTW game",
        "",
        "> BTW game means By the way, play! It is a free browser-game catalog for quick breaks, casual players, kids, and students.",
        "",
        f"- Canonical site: {SITE_URL}/",
        f"- Full LLM reference: {SITE_URL}/llms-full.txt",
        f"- Sitemap: {SITE_URL}/sitemap.xml",
        f"- All games catalog: {SITE_URL}/games ({len(games):,} browser games across {len(categories)} categories)",
        "- Markdown content negotiation: send `Accept: text/markdown` on `/`, `/games`, `/best/*`, `/categories/*`, and site policy pages.",
        "",
        "## Core & Best-Game Guides",
        f"- [About BTW game]({SITE_URL}/about): Brand mission and how the catalog works.",
        f"- [Editorial Policy]({SITE_URL}/editorial-policy): Ranking transparency, NEW window (14 days), and verification scope.",
        f"- [Contact]({SITE_URL}/contact): Report broken embeds or publisher inquiries.",
    ]
    for definition in BEST_PAGE_DEFINITIONS:
        lines.append(f"- [{definition['title']}]({SITE_URL}/best/{definition['slug']}): {definition['description']}")
    lines.extend(["", f"## All Categories ({len(categories)})"])
    for category in categories:
        count = sum(1 for game in games if matches_category(game, category))
        guide = category_guide(category)
        lines.append(f"- [{category}]({SITE_URL}{category_url(category)}) ({count} games): {guide['intro']}")
    lines.extend(["", "## Popular Browser Games"])
    for game in popular[:12]:
        lines.append(f"- [{clean_text(game.get('title'))}]({game_full_url(normalize_slug(game.get('slug')))}) — {clean_text(game.get('category_name') or 'Games')}")
    lines.extend([
        "",
        "## Content & Accuracy Notes",
        "- Browsing BTW game requires no account and no site download; individual third-party game providers may have their own account or device requirements.",
        "- Game pages provide category placement, controls when confirmed from source listings, device support notes, FAQ, and related games.",
        "- Unconfirmed controls are explicitly labeled as awaiting confirmation rather than invented.",
    ])
    Path(output_dir, "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

def generate_llms_full_txt(games, output_dir="static_html"):
    categories = get_all_categories(games)
    popular = sorted(games, key=catalog_popularity, reverse=True)
    lines = [
        "# BTW game — Complete Reference for AI Systems",
        "",
        f"Canonical URL: {SITE_URL}/",
        f"Catalog snapshot: {len(games):,} free HTML5 browser games across {len(categories)} categories.",
        "",
        "## Brand & Positioning",
        "BTW game ('By the way, play!') is an independent free browser-game directory designed for quick play breaks on desktop, Chromebook, and mobile web browsers.",
        "- No BTW game account or app installer is required to browse the catalog.",
        "- Games run inside third-party HTML5 browser embeds; individual providers control account prompts, saving, and device support.",
        "- Every game page pairs the playable embed with source-checked facts, controls (or an explicit unconfirmed notice), FAQ, and related picks.",
        "",
        "## Best-Game Curated Guides",
    ]
    for definition in BEST_PAGE_DEFINITIONS:
        picks = select_best_games(games, definition)[:10]
        lines.extend([
            f"### {definition['title']} ({SITE_URL}/best/{definition['slug']})",
            definition["intro"],
            "",
            "Featured picks: " + ", ".join(
                f"[{clean_text(game.get('title'))}]({game_full_url(normalize_slug(game.get('slug')))})"
                for game in picks
            ),
            "",
        ])
        for question, answer in definition["faq"]:
            lines.append(f"- **Q: {question}** {answer}")
        lines.append("")

    lines.extend(["## Categories Directory", ""])
    for category in categories:
        cat_games = sorted([g for g in games if matches_category(g, category)], key=catalog_popularity, reverse=True)
        guide = category_guide(category)
        top_names = ", ".join(clean_text(g.get("title")) for g in cat_games[:6])
        lines.append(f"### {category} ({len(cat_games)} games) — {SITE_URL}{category_url(category)}")
        lines.append(guide["intro"])
        if top_names:
            lines.append(f"Notable titles: {top_names}.")
        lines.append("")

    lines.extend(["## Top Popular Games", ""])
    for game in popular[:25]:
        lines.append(
            f"- [{clean_text(game.get('title'))}]({game_full_url(normalize_slug(game.get('slug')))}) "
            f"({clean_text(game.get('category_name') or 'Games')}): {truncate(game.get('description') or '', 140)}"
        )

    lines.extend(["", "## Editorial Policy & Trust"])
    for slug, title, description, sections, _ in TRUST_PAGE_DEFINITIONS:
        if slug in {"about", "editorial-policy"}:
            lines.append(f"### {title} ({SITE_URL}/{slug})")
            lines.append(description)
            for heading, body in sections:
                lines.append(f"- **{heading}**: {body}")
            lines.append("")

    Path(output_dir, "llms-full.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

def generate_markdown_mirrors(games, output_dir="static_html"):
    md_root = Path(output_dir) / "md"
    if md_root.exists():
        shutil.rmtree(md_root)
    (md_root / "best").mkdir(parents=True, exist_ok=True)
    (md_root / "categories").mkdir(parents=True, exist_ok=True)

    categories = get_all_categories(games)
    popular = sorted(games, key=catalog_popularity, reverse=True)

    # 1. Home page markdown
    home_lines = [
        "# BTW game — Play Free Online Browser Games",
        "",
        f"Canonical URL: {SITE_URL}/",
        f"BTW game ('By the way, play!') catalogs {len(games):,} free browser games across {len(categories)} categories for quick breaks.",
        "",
        "## Popular Picks",
    ]
    home_lines.extend(
        f"- [{clean_text(g.get('title'))}]({game_full_url(normalize_slug(g.get('slug')))}) ({clean_text(g.get('category_name') or 'Games')})"
        for g in popular[:24]
    )
    home_lines.extend(["", "## Curated Guides"])
    home_lines.extend(
        f"- [{item['title']}]({SITE_URL}/best/{item['slug']}): {item['description']}"
        for item in BEST_PAGE_DEFINITIONS
    )
    home_lines.extend(["", "## Categories"])
    home_lines.extend(
        f"- [{cat}]({SITE_URL}{category_url(cat)})"
        for cat in categories
    )
    home_lines.extend([
        "",
        "## FAQ",
        "- **What is BTW game?** BTW game is a free browser game catalog for quick breaks. The name means By the way, play!",
        "- **Are games on BTW game free?** Yes. BTW game focuses on free online games that open in the browser without a download from the site.",
        "- **Do I need to install anything?** No. Open a game page and play directly in the browser when the game is available for your device.",
    ])
    (md_root / "index.md").write_text("\n".join(home_lines) + "\n", encoding="utf-8")

    # 2. All games page markdown
    games_lines = [
        "# All Free Online Browser Games | BTW game",
        "",
        f"Canonical URL: {SITE_URL}/games",
        f"Browse {len(games):,} free browser games across {len(categories)} categories.",
        "",
        "## Categories",
    ]
    games_lines.extend(
        f"- [{cat}]({SITE_URL}{category_url(cat)})"
        for cat in categories
    )
    games_lines.extend(["", "## Top Games"])
    games_lines.extend(
        f"- [{clean_text(g.get('title'))}]({game_full_url(normalize_slug(g.get('slug')))}) — {clean_text(g.get('category_name') or 'Games')}"
        for g in popular[:40]
    )
    (md_root / "games.md").write_text("\n".join(games_lines) + "\n", encoding="utf-8")

    # 3. Trust / static pages markdown
    for slug, title, description, sections, faq_items in TRUST_PAGE_DEFINITIONS:
        page_lines = [f"# {title} | BTW game", "", f"Canonical URL: {SITE_URL}/{slug}", "", description, ""]
        for heading, body in sections:
            page_lines.extend([f"## {heading}", body, ""])
        if faq_items:
            page_lines.append("## FAQ")
            for question, answer in faq_items:
                page_lines.append(f"- **{question}** {answer}")
        (md_root / f"{slug}.md").write_text("\n".join(page_lines) + "\n", encoding="utf-8")

    # 4. Best pages markdown
    for definition in BEST_PAGE_DEFINITIONS:
        picks = select_best_games(games, definition)
        best_lines = [
            f"# {definition['h1']} | BTW game",
            "",
            f"Canonical URL: {SITE_URL}/best/{definition['slug']}",
            "",
            definition["intro"],
            "",
            f"## Top {len(picks)} Picks",
        ]
        best_lines.extend(
            f"- [{clean_text(g.get('title'))}]({game_full_url(normalize_slug(g.get('slug')))}) ({clean_text(g.get('category_name') or 'Games')})"
            for g in picks
        )
        best_lines.append("")
        for heading, body in definition["sections"]:
            best_lines.extend([f"## {heading}", body, ""])
        best_lines.append("## FAQ")
        for question, answer in definition["faq"]:
            best_lines.append(f"- **{question}** {answer}")
        (md_root / "best" / f"{definition['slug']}.md").write_text("\n".join(best_lines) + "\n", encoding="utf-8")

    # 5. Category pages markdown
    for category in categories:
        cat_games = sorted([g for g in games if matches_category(g, category)], key=catalog_popularity, reverse=True)
        if not cat_games:
            continue
        guide = category_guide(category)
        cat_lines = [
            f"# {guide['title']} | BTW game",
            "",
            f"Canonical URL: {category_full_url(category)}",
            f"Total games in category: {len(cat_games)}",
            "",
            guide["intro"],
            "",
            "## Popular Games",
        ]
        cat_lines.extend(
            f"- [{clean_text(g.get('title'))}]({game_full_url(normalize_slug(g.get('slug')))})"
            for g in cat_games[:30]
        )
        cat_lines.append("")
        for heading, body in guide["sections"]:
            cat_lines.extend([f"## {heading}", body, ""])
        cat_lines.append("## FAQ")
        for question, answer in guide["faq"]:
            cat_lines.append(f"- **{question}** {answer}")
        (md_root / "categories" / f"{category_slug(category)}.md").write_text("\n".join(cat_lines) + "\n", encoding="utf-8")

def cleanup_static_artifacts(output_dir="static_html"):
    root = Path(output_dir)
    for unwanted in (".DS_Store", "README.md"):
        target = root / unwanted
        if target.exists():
            target.unlink()

def generate_listing_pages(games, sync_static_sources=True):
    games = [normalize_game_data(game) for game in games]
    games = sorted(games, key=catalog_popularity, reverse=True)
    os.makedirs('static_html/categories', exist_ok=True)
    copy_root_favicon()
    write_site_manifest(("static", "static_html") if sync_static_sources else ("static_html",))
    if os.path.exists('static/assets'):
        if os.path.exists('static_html/assets'):
            shutil.rmtree('static_html/assets')
        shutil.copytree('static/assets', 'static_html/assets')
    write_catalog_index_json(games)
    index_html = generate_index_page(games)
    games_html = generate_games_page(games)
    write_html_file('static_html/index.html', index_html)
    write_html_file('static_html/games.html', games_html)
    if sync_static_sources:
        write_html_file('static/index.html', index_html)
        write_html_file('static/games.html', games_html)
    categories = get_all_categories(games)
    expected_files = {f"{category_slug(category)}.html" for category in categories}
    for old_page in Path('static_html/categories').glob('*.html'):
        if old_page.name not in expected_files:
            old_page.unlink()
    generated = []
    for category in categories:
        html = generate_category_page(category, games)
        if not html:
            continue
        path = f"static_html/categories/{category_slug(category)}.html"
        write_html_file(path, html)
        generated.append(category)
    with open('static_html/categories.json', 'w', encoding='utf-8') as f:
        json.dump([{"name": category, "slug": category_slug(category), "url": category_url(category)} for category in generated], f, ensure_ascii=False, indent=2)
    best_pages = generate_best_pages(games)
    trust_pages = generate_trust_pages()
    generate_llms_txt(games)
    generate_llms_full_txt(games)
    generate_markdown_mirrors(games)
    write_cf_headers()
    cleanup_static_artifacts()
    print(f"📚 Generated index, games, {len(generated)} category pages, {len(best_pages)} best pages, {len(trust_pages)} trust pages, llms-full.txt, and markdown mirrors")

def generate_404_page(games):
    cards = "\n".join(render_game_card(game) for game in sorted(games, key=catalog_popularity, reverse=True)[:6])
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    {render_site_icons()}
    <meta name="robots" content="noindex, follow">
    <title>Page not found | BTW game</title>
    <link rel="stylesheet" href="/assets/css/site.css">
</head>
<body>
    {render_header()}
    <main class="container">
        <section class="list-page-header">
            <div>
                <p>404</p>
                <h1 class="section-title">Page not found</h1>
                <p>That link may have changed, or the page is no longer available.</p>
                <a class="button-primary" href="/games">Browse games</a>
            </div>
        </section>
        <section class="games-section" aria-labelledby="tryGamesTitle">
            <h2 class="section-title" id="tryGamesTitle">Try another game</h2>
            <div class="games-grid">{cards}</div>
        </section>
    </main>
    {render_footer()}
    {render_nav_script()}
</body>
</html>'''

def generate_game_page(game_data, related_games):
    """Generate static HTML for a game page"""
    game_data = normalize_game_data(game_data)
    related_games = [normalize_game_data(game) for game in related_games]

    # Basic game information
    title = clean_text(game_data.get('title', 'Unknown Game'))
    description = clean_text(game_data.get('description', ''))
    long_description = clean_text(game_data.get('long_description', description))
    thumbnail_url = clean_text(game_data.get('thumbnail_url', ''))
    iframe_url = clean_text(game_data.get('iframe_url') or game_data.get('game_url', ''))
    category_name = clean_text(game_data.get('category_name', 'General'))
    rating = game_data.get('rating', 0)
    total_plays = game_data.get('total_plays', 0)
    tags = game_data.get('standardized_tags') or standardize_game_tags(game_data)
    features = clean_value(game_data.get('features', []))
    controls = clean_value(game_data.get('controls', {}))
    release_date = clean_text(game_data.get('release_date', ''))
    slug = normalize_slug(game_data.get('slug', ''))
    expanded_description, how_to_play, controls_text, tips, compatibility_notes, loading_help, rights_notice, seo_description = build_game_content(
        title,
        description,
        long_description,
        category_name,
        tags,
        controls,
        iframe_url,
        rating,
        total_plays,
        game_guide(game_data),
        game_data.get('supported_devices'),
    )
    faq_items = build_game_faq(title, category_name, controls, iframe_url, game_guide(game_data), game_data)
    if game_data.get('content_status') == 'needs_review':
        how_to_play = "The source instructions for this listing are awaiting confirmation. Check the provider's current instructions before playing."
        tips = ["Read the provider's current instructions before starting.", "Browser and device requirements may change; the source controls have not been confirmed."]
    game_page_title = build_unique_page_title(title, category_name, slug)
    jsonld_html = build_game_jsonld(game_data, tags, faq_items, seo_description)
    title_html = html_escape(title)
    description_html = html_escape(description)
    expanded_description_html = html_escape(expanded_description)
    how_to_play_html = html_escape(how_to_play)
    controls_text_html = html_escape(controls_text)
    compatibility_notes_html = html_escape(compatibility_notes)
    loading_help_html = html_escape(loading_help)
    rights_notice_html = html_escape(rights_notice)
    tips_html = ''.join(f'<li>{html_escape(tip)}</li>' for tip in tips)
    faq_html = render_faq_html(faq_items)
    category_html = html_escape(category_name)
    title_attr = html_escape(title, quote=True)
    page_title_attr = html_escape(game_page_title, quote=True)
    description_attr = html_escape(seo_description, quote=True)
    slug_attr = html_escape(slug, quote=True)
    iframe_attr = html_escape(iframe_url, quote=True)
    thumbnail_attr = html_escape(site_absolute_url(thumbnail_url), quote=True)
    category_href = category_url(category_name)
    category_href_attr = html_escape(category_href, quote=True)
    metric_items = []
    if game_data.get('source_rating'):
        metric_source_name = {'crazygames': 'CrazyGames', 'minigame': 'Minigame'}.get(game_data.get('source'), 'Source')
        metric_items.append((f'{metric_source_name} rating', f"{game_data['source_rating']:.1f}/{game_data.get('source_rating_scale', 5)}"))
    elif rating:
        metric_items.append(('Catalog rating', f'{rating:.1f}/5'))
    if total_plays:
        metric_items.append(('Catalog play count', f'{total_plays:,}'))
    if game_data.get('source_upvotes'):
        metric_items.append(('CrazyGames votes', f"{game_data['source_upvotes']:,}"))
    metric_pills = ''.join(f'<span class="meta-pill">{html_escape(label)} {html_escape(value)}</span>' for label, value in metric_items)
    metric_rows = ''.join(
        f'<div class="control-item"><span>{html_escape(label)}</span><span class="control-key">{html_escape(value)}</span></div>'
        for label, value in metric_items
    )

    # Generate related games HTML
    related_games_html = ""
    play_next_html = ""
    if related_games:
        for related_game in related_games:
            related_thumbnail = clean_text(related_game.get('thumbnail_url', ''))
            related_slug = html_escape(normalize_slug(related_game.get('slug', '')))
            related_title_raw = clean_text(related_game.get('title', ''))
            related_title = html_escape(related_title_raw)
            related_category = html_escape(clean_text(related_game.get('category_name') or category_name))
            related_fallback = html_escape(get_fallback_label(related_title_raw))
            related_img = ''
            if related_thumbnail:
                escaped_thumbnail = html_escape(related_thumbnail, quote=True)
                related_img = f'<img src="{escaped_thumbnail}" alt="{related_title}" loading="lazy" onerror="this.style.display=\'none\'; this.nextElementSibling.style.display=\'grid\';">'
            related_games_html += f'''
                <a class="game-card wide" href="/games/{related_slug}">
                    <div class="game-thumbnail">
                        {related_img}
                        <div class="thumbnail-fallback" style="{'display:none;' if related_thumbnail else ''}">{related_fallback}</div>
                        <div class="game-info">
                            <h3 class="game-title">{related_title}</h3>
                        </div>
                    </div>
                </a>
            '''
            play_next_html += f'''
                <a class="play-next-item" href="/games/{related_slug}">
                    <div class="play-next-thumb">
                        {related_img}
                        <div class="thumbnail-fallback" style="{'display:none;' if related_thumbnail else ''}">{related_fallback}</div>
                    </div>
                    <div class="play-next-copy">
                        <strong>{related_title}</strong>
                        <span>{related_category}</span>
                    </div>
                </a>
            '''

    # Generate features HTML
    features_html = ""
    if features:
        for feature in features:
            features_html += f'''
                        <li>
                            <div class="feature-icon">✓</div>
                            <span>{html_escape(str(feature))}</span>
                        </li>
            '''

    # Generate controls HTML
    controls_html = ""
    if controls:
        for key, description in controls.items():
            controls_html += f'''
                        <div class="control-item">
                            <span class="control-key">{html_escape(str(key))}</span>
                            <span>{html_escape(str(description))}</span>
                        </div>
            '''

    # Generate tags HTML
    tags_html = ""
    if tags:
        for tag in tags:
            tags_html += f'<span class="tag">{html_escape(str(tag))}</span>'

    # Format release date
    release_date_formatted = "Not provided"
    if release_date:
        try:
            from datetime import datetime
            date_obj = datetime.fromisoformat(release_date.replace('Z', '+00:00'))
            release_date_formatted = date_obj.strftime('%B %d, %Y')
        except:
            release_date_formatted = release_date

    game_embed_html = ""
    if iframe_url:
        game_embed_html = f'''
        <section class="game-container" id="gameContainer">
            <div class="game-wrapper">
                <div class="loading-indicator">Loading game...</div>
                <iframe id="gameIframe" class="game-iframe" src="{iframe_attr}" title="{title_html}" allowfullscreen loading="lazy" onload="this.previousElementSibling.style.display='none'"></iframe>
            </div>
        </section>'''

    tags_section_html = f'<div class="game-tags">{tags_html}</div>' if tags_html else ''
    features_card_html = f'<div class="info-card"><h3 class="card-title">Game Features</h3><ul class="features-list">{features_html}</ul></div>' if features_html else ''
    controls_card_html = f'<div class="info-card"><h3 class="card-title">Controls</h3><div class="controls-grid">{controls_html}</div></div>' if controls_html else ''
    fact_rows = ''.join(f'<div><dt>{html_escape(name)}</dt><dd>{html_escape(value)}</dd></div>' for name, value in game_facts(game_data))
    fact_summary_html = f'''
                        <section class="fact-summary-card" aria-labelledby="factSummaryTitle">
                            <h2 class="card-title" id="factSummaryTitle">{title_html} facts</h2>
                            <dl class="fact-summary-grid">
                                {fact_rows}
                            </dl>
                        </section>
    '''
    guide = game_guide(game_data)
    source_url = guide.get('source_url') or game_data.get('game_url') or ''
    source_reference_html = ''
    if urlparse(source_url).scheme in {'http', 'https'}:
        label = source_name(game_data) or 'Original'
        source_reference_html = f'<p>Source: <a href="{html_escape(source_url, quote=True)}" rel="external">{html_escape(label)} game listing</a>.</p>'
    if game_data.get('source_checked_at'):
        source_reference_html += f'<p>Source information checked: <time data-check-timestamp datetime="{html_escape(game_data["source_checked_at"], quote=True)}">{html_escape(game_data["source_checked_at"][:10])}</time>. This is a source metadata check.</p>'
    if game_data.get('source_check_status') == 'unconfirmed':
        attempted = game_data.get('source_check_attempted_at', '')
        source_reference_html += f'<p role="note">Source instructions awaiting confirmation. Last attempt: <time data-check-timestamp datetime="{html_escape(attempted, quote=True)}">{html_escape(attempted[:10])}</time>.</p>'
    if game_data.get('editorial_reviewed_at') and game_data.get('editorial_reviewer'):
        source_reference_html += f'<p>Editorial review recorded: <time data-check-timestamp>{html_escape(game_data["editorial_reviewed_at"][:10])}</time>.</p>'
    else:
        source_reference_html += '<p>Editorial review: No separate review record.</p>'
    if game_data.get('player_checked_at'):
        source_reference_html += f'<p>Player check: {html_escape(game_data.get("player_check_scope", "scope not recorded"))} on <time data-check-timestamp>{html_escape(game_data["player_checked_at"][:10])}</time>. This does not cover a full playthrough.</p>'
    else:
        source_reference_html += '<p>Player check: No recorded gameplay check. Source availability is not a full play-test.</p>'
    source_reference_html += '<p>Page content updated: <time data-page-updated></time>. <a href="/editorial-policy">Editorial policy</a></p>'
    related_section_html = f'''
                <section class="related-games">
                    <div class="section-header">
                        <div>
                            <h2 class="section-title">More games to try</h2>
                            <p class="section-note">Games from the same shelf as {title_html}.</p>
                        </div>
                        <a href="/games" class="view-all-btn">View all games</a>
                    </div>
                    <div class="games-grid compact">{related_games_html}</div>
                </section>''' if related_games_html else ''
    play_next_section_html = f'''
                        <aside class="play-next-panel" aria-label="Play next">
                            <div class="play-next-header">
                                <h2 class="card-title">Play next</h2>
                                <a href="{category_href_attr}" class="view-all-btn">More</a>
                            </div>
                            <div class="play-next-list">{play_next_html}</div>
                        </aside>''' if play_next_html else ''

    html_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    {render_site_icons()}
    <meta name="description" content="{description_attr}">
    <meta name="keywords" content="free online game, browser game, BTW game, {category_html}, {', '.join(html_escape(str(tag)) for tag in tags)}">
    <meta name="author" content="BTW game">
    <meta property="og:title" content="{title_attr} | BTW game">
    <meta property="og:description" content="{description_attr}">
    {render_social_meta(site_absolute_url(thumbnail_url) if thumbnail_url else SOCIAL_IMAGE, f'{title} game artwork' if thumbnail_url else SOCIAL_IMAGE_ALT)}
    <meta property="og:url" content="https://btwgame.com/games/{slug_attr}">
    <meta property="og:type" content="website">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{title_attr} | BTW game">
    <meta name="twitter:description" content="{description_attr}">
    <link rel="canonical" href="https://btwgame.com/games/{slug_attr}">
    {render_discovery_links()}
    <link rel="stylesheet" href="/assets/css/site.css">
    {jsonld_html}

    <!-- Google tag (gtag.js) with production-host guard -->
    {render_ga_head_snippet()}
    <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8930741225505243"
         crossorigin="anonymous"></script>

    <title>{page_title_attr}</title>
    <script src="/assets/js/catalog-status.js" defer></script>
    <script src="/assets/js/analytics.js" defer></script>
</head>
<body data-page-type="game" data-game-slug="{slug_attr}" data-game-title="{title_attr}" data-game-category="{html_escape(category_name, quote=True)}" data-game-source="{html_escape(clean_text(game_data.get('source') or 'catalog'), quote=True)}">
    {render_header("games")}

    <main class="container">
        <div class="app-layout detail-app-layout">
            <aside class="side-rail" aria-label="Game navigation">
                <section class="rail-panel">
                    <h2 class="rail-title">Explore</h2>
                    <ul class="rail-links">
                        <li><a href="/"><span class="rail-icon">⌂</span>Home</a></li>
                        <li><a href="/games"><span class="rail-icon">▦</span>All games</a></li>
                        <li><a href="/best/free-online-games"><span class="rail-icon">★</span>Best games</a></li>
                        <li><a href="/best/unblocked-games"><span class="rail-icon">✓</span>Unblocked</a></li>
                        <li><a href="/games?filter=new"><span class="rail-icon">✦</span>New games</a></li>
                        <li><a href="/games?filter=featured"><span class="rail-icon">◆</span>Featured</a></li>
                    </ul>
                </section>
                <section class="rail-panel">
                    <h2 class="rail-title">Category</h2>
                    <ul class="rail-links">
                        <li><a href="{category_href_attr}" aria-current="page"><span class="rail-icon">●</span>{category_html}</a></li>
                        {render_rail_links(category_name)}
                    </ul>
                </section>
            </aside>

            <div>
                <section class="game-stage-layout" aria-label="{title_html}">
                    <div class="game-stage-main">
                        {game_embed_html}

                        <div class="game-title-bar">
                            <div>
                                <div class="game-breadcrumbs">
                                    <a href="/games">Games</a>
                                    <span>/</span>
                                    <a href="{category_href_attr}">{category_html}</a>
                                </div>
                                <h1 class="game-detail-title">{title_html}</h1>
                            </div>
                            <div class="game-action-row">
                                <a class="button-primary" href="#gameContainer">Play now</a>
                                {('<button type="button" class="button-secondary" id="fullscreenBtn">Fullscreen</button>' if iframe_url else '')}
                                <a class="button-secondary" href="{category_href_attr}">More {category_html}</a>
                            </div>
                        </div>

                        <div class="game-meta-row" aria-label="Game details">
                            {metric_pills}
                            <span class="meta-pill">{category_html}</span>
                            <span class="meta-pill">Added to BTW game {html_escape(str(game_data.get('catalog_added_at', '')[:10]) or 'Date not confirmed')}</span>
                        </div>
                    </div>
                    {play_next_section_html}
                </section>

                <section class="game-info-layout" aria-label="About and controls">
                    <div class="game-description-panel">
                        <h2 class="card-title">About {title_html}</h2>
                        <p>{expanded_description_html}</p>
                        {tags_section_html}
                        {fact_summary_html}
                        <h2 class="card-title">How to play {title_html}</h2>
                        <p>{how_to_play_html}</p>
                        <h2 class="card-title">Controls</h2>
                        <p>{controls_text_html}</p>
                        <h2 class="card-title">Tips for {title_html}</h2>
                        <ul class="features-list">{tips_html}</ul>
                        <h2 class="card-title">Device and browser notes</h2>
                        <p>{compatibility_notes_html}</p>
                        <h2 class="card-title">If the game does not load</h2>
                        <p>{loading_help_html}</p>
                        <h2 class="card-title">Source and rights note</h2>
                        {source_reference_html}
                        <p>{rights_notice_html}</p>
                        <h2 class="card-title">FAQ</h2>
                        <div class="faq-list">{faq_html}</div>
                    </div>

                    <aside class="game-sidebar" aria-label="Game help">
                        {features_card_html}
                        {controls_card_html}
                        <div class="info-card">
                            <h2 class="card-title">Game info</h2>
                            <div class="controls-grid">
                                <div class="control-item"><span>Category</span><span class="control-key">{category_html}</span></div>
                                {metric_rows}
                            </div>
                        </div>
                    </aside>
                </section>

                {related_section_html}
            </div>
        </div>
    </main>

    {render_footer()}

    {render_nav_script()}
</body>
</html>'''

    return html_content

def save_all_games_json(all_games_data):
    """Save all games data to static_html/all_games.json"""
    try:
        games_json_data = {
            "metadata": {
                "total_games": len(all_games_data),
                "generated_at": datetime.now().isoformat(),
                "website": "BTW game",
                "api_base_url": BASE_URL
            },
            "games": all_games_data
        }

        with open('static_html/all_games.json', 'w', encoding='utf-8') as f:
            json.dump(games_json_data, f, indent=2, ensure_ascii=False)

        slug_file = Path('static_html/game_slugs.txt')
        if slug_file.exists():
            active_slugs = {game['slug'] for game in all_games_data}
            existing_slugs = [normalize_slug(slug) for slug in slug_file.read_text(encoding='utf-8').splitlines()]
            slug_file.write_text(''.join(f'{slug}\n' for slug in existing_slugs if slug in active_slugs), encoding='utf-8')

        new_games = [game for game in all_games_data if game.get('is_new') or game.get('isNew')]
        with open('static_html/new_games.json', 'w', encoding='utf-8') as f:
            json.dump({"games": new_games}, f, indent=2, ensure_ascii=False)

        print(f"📊 Updated static_html/all_games.json with {len(all_games_data)} games")
        return True
    except Exception as e:
        print(f"❌ Error saving all_games.json: {e}")
        return False

def fetch_all_games_from_db():
    """Fetch all game slugs directly from database"""
    try:
        from app import create_app, db
        from models import Game

        app = create_app()
        with app.app_context():
            games = Game.query.filter_by(is_active=True).all()
            slugs = [game.slug for game in games]
            print(f"📊 Fetched {len(slugs)} games from database")
            return slugs
    except Exception as e:
        print(f"❌ Error fetching from database: {e}")
        return None

def load_external_static_games():
    """Load extra static game records from optional source files."""
    external_games = []
    for path in ['crazygames_games.json', 'minigame_games.json']:
        if not os.path.exists(path):
            continue
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            games = data.get('games', []) if isinstance(data, dict) else data
            for game in games:
                if game.get('title') and game.get('iframe_url'):
                    external_games.append(normalize_game_data(game))
            print(f"📦 Loaded {len(games)} external games from {path}")
        except Exception as e:
            print(f"⚠️  Failed to load {path}: {e}")
    return external_games

def build_static_catalog(games, skip_thumbnail_cache=False):
    seed_content_dates()
    all_games_data = prepare_catalog(games)
    excluded_count = len(games) - len(all_games_data)
    if excluded_count:
        print(f"Excluded {excluded_count} games with blocked embed providers")
    if not skip_thumbnail_cache:
        all_games_data = cache_game_thumbnails(all_games_data)
    os.makedirs('static_html/games', exist_ok=True)
    expected_pages = {f"{game['slug']}.html" for game in all_games_data}
    for old_page in Path('static_html/games').glob('*.html'):
        if old_page.name not in expected_pages:
            old_page.unlink()
    errors = []
    for game in all_games_data:
        related = [
            item for item in all_games_data
            if item['slug'] != game['slug'] and matches_category(item, game['category_name'])
        ][:6]
        try:
            write_html_file(f"static_html/games/{game['slug']}.html", generate_game_page(game, related))
        except Exception as error:
            errors.append((game['slug'], str(error)))
    if errors:
        raise RuntimeError(f"Game page generation failed: {errors[:5]}")
    if not save_all_games_json(all_games_data):
        raise RuntimeError("Could not write catalog data")
    generate_listing_pages(all_games_data)
    write_html_file('static_html/404.html', generate_404_page(all_games_data))
    retired_count = write_retired_game_routes(all_games_data, include_markdown_routes=True)
    cleanup_static_artifacts()
    print(f"Generated edge 404 + Markdown negotiation routes ({retired_count} retired games)")
    print(f"Generated {len(all_games_data)} game pages and the deployment 404 page; errors: 0")


def main():
    """Generate all static game pages and update all_games.json"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-file', help='Rebuild from a catalog snapshot without the database or API')
    parser.add_argument('--skip-thumbnail-cache', action='store_true', help='Reuse existing thumbnail files')
    args = parser.parse_args()
    if args.data_file:
        data = json.loads(Path(args.data_file).read_text(encoding='utf-8'))
        games = data.get('games', []) if isinstance(data, dict) else data
        by_slug = {normalize_slug(game.get('slug')): game for game in games}
        for extra in load_external_static_games():
            old = by_slug.get(extra['slug'], {})
            merged = merge_catalog_record(old, extra)
            by_slug[extra['slug']] = merged
        if not by_slug:
            raise ValueError('The catalog snapshot contains no games')
        build_static_catalog(list(by_slug.values()), args.skip_thumbnail_cache)
        return

    print("🚀 Generating static game pages and updating all_games.json...")

    # Try to get game slugs from database first
    game_slugs = fetch_all_games_from_db()

    # Fallback to game_slugs.txt if database fetch fails
    if not game_slugs:
        print("⚠️  Database fetch failed, trying game_slugs.txt...")
        try:
            with open('static_html/game_slugs.txt', 'r') as f:
                game_slugs = [line.strip() for line in f if line.strip()]
        except FileNotFoundError:
            print("❌ game_slugs.txt not found and database fetch failed!")
            print("💡 Make sure the database is set up or game_slugs.txt exists")
            return

    print(f"📋 Found {len(game_slugs)} games to process")

    # Create games directory
    os.makedirs('static_html/games', exist_ok=True)

    error_count = 0
    all_games_data = []
    seen_slugs = set()

    for slug in game_slugs:
        print(f"📄 Processing {slug}...")

        # Fetch game data
        game_data = fetch_game_data(slug)
        if not game_data:
            error_count += 1
            continue
        game_data = normalize_game_data(game_data)
        normalized_slug = game_data.get('slug')

        # Add to all games collection with standardized tags
        game_data_with_tags = game_data.copy()
        game_data_with_tags['standardized_tags'] = standardize_game_tags(game_data)
        if normalized_slug in seen_slugs:
            print(f"⚠️  Skipping duplicate slug after normalization: {normalized_slug}")
            continue
        seen_slugs.add(normalized_slug)
        all_games_data.append(game_data_with_tags)


    external_games = load_external_static_games()
    for game_data in external_games:
        normalized_slug = game_data.get('slug')
        if not normalized_slug or normalized_slug in seen_slugs:
            continue
        print(f"📄 Processing external {normalized_slug}...")
        game_data_with_tags = game_data.copy()
        game_data_with_tags['standardized_tags'] = standardize_game_tags(game_data)
        seen_slugs.add(normalized_slug)
        all_games_data.append(game_data_with_tags)

    if error_count:
        raise RuntimeError(f"Could not load {error_count} games; existing pages were not rebuilt")
    build_static_catalog(all_games_data, args.skip_thumbnail_cache)

if __name__ == "__main__":
    main()
