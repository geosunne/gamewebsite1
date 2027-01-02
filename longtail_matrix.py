"""Long-tail keyword content matrix and topic-cluster matching for BTW game."""
import re

TRUST_STATIC_PAGES = [
    "/about",
    "/contact",
    "/privacy",
    "/terms",
    "/editorial-policy",
]

PILLAR_META = {
    "play-style": {
        "label": "Play Style & Device Guides",
        "eyebrow": "Play-style guide",
        "description": "Browser game collections organized by device, session length, controls, and where you play.",
    },
    "action-racing": {
        "label": "Racing, Stunt & Action Niches",
        "eyebrow": "Sub-genre guide",
        "description": "Focused browser game collections for drifting, trucks, mega ramps, bikes, stickman battles, zombies, and ragdoll physics.",
    },
    "puzzle-classics": {
        "label": "Puzzle, Escape, Cooking & Classics",
        "eyebrow": "Topic guide",
        "description": "Evergreen long-tail hubs for escape rooms, Papa's cooking games, solitaire, mahjong, logic brain teasers, clickers, and match-3.",
    },
    "alternatives": {
        "label": "Games Like Popular Hits",
        "eyebrow": "Alternatives guide",
        "description": "Handpicked free HTML5 browser alternatives to Slope, Papa's Pizzeria, Bloxd.io, Stick War, Drift Hunters, Geometry Dash, and 2048.",
    },
}

BEST_PAGE_DEFINITIONS = [
    # ------------------------------------------------------------------
    # Pillar 1: Play Style & Device Guides (10 pages)
    # ------------------------------------------------------------------
    {
        "slug": "free-online-games",
        "pillar": "play-style",
        "target_keyword": "best free online browser games no download",
        "title": "Best Free Online Browser Games",
        "description": "Play top free online browser games on BTW game with instant HTML5 loading, verified controls, curated topic guides, and zero downloads required.",
        "h1": "Best free online browser games",
        "intro": "Start here to explore BTW game's curated long-tail collections and top-rated HTML5 browser games. Every title opens directly in your browser with no installer required from our site.",
        "related_categories": ["Action", "Puzzle", "Racing", "Casual", "Sports"],
        "is_generic_hub": True,
        "selectors": {
            "categories": ["Action", "Puzzle", "Racing", "Casual", "Sports"],
        },
        "sections": [
            ("How this catalog matrix is organized", "Instead of dumping 2,300+ titles into one endless wall, BTW game groups picks into focused play-style, device, and sub-genre guides—so you can jump straight to drift cars, one-hand mouse games, Chromebook breaks, or classic solitaire."),
            ("How to choose your first game", "Pick Action or Racing for fast energy, Puzzle or Solitaire for calmer focus, Two-Player for shared-keyboard matches, or Quick Games when you only have five minutes."),
        ],
        "faq": [
            ("Are all online games on BTW game free?", "Yes. BTW game curates free HTML5 browser games that launch without a site download or mandatory BTW game account."),
            ("Do I need to install plugins or Flash?", "No. The catalog focuses on modern HTML5 browser embeds that run on Chrome, Edge, Safari, Firefox, and Chromebooks."),
            ("How do I find a specific sub-genre like drift or stickman games?", "Use the Long-Tail Topic Matrix below or the left category rail to jump straight to focused guides like Drift Car Games, Stickman Games, or Solitaire & Mahjong."),
        ],
    },
    {
        "slug": "unblocked-games",
        "pillar": "play-style",
        "target_keyword": "unblocked html5 browser games for chromebook",
        "title": "Best Unblocked HTML5 Games for Chromebook",
        "description": "Play free HTML5 unblocked browser games on desktop and Chromebook at BTW game with no downloads, clear controls, and fast-loading quick breaks.",
        "h1": "Best unblocked browser games for Chromebook",
        "intro": "These lightweight HTML5 browser games run directly inside modern desktop and Chromebook browsers without desktop installers or Flash plugins from BTW game. Always follow your school, library, or workplace network rules.",
        "related_categories": ["Puzzle", "Casual", "Arcade", "Runner", "Word & Trivia", "Sports"],
        "is_generic_hub": True,
        "selectors": {
            "categories": ["Puzzle", "Casual", "Arcade", "Runner", "Word & Trivia", "Sports"],
            "tags": ["html5", "casual", "puzzle", "arcade"],
        },
        "sections": [
            ("Built for standard Chromebook and laptop browsers", "Every pick on this page runs through standard web embeds rather than executable installers, keeping startup fast even on modest school or work laptops."),
            ("Easy to pause between classes or tasks", "Puzzle, word, runner, and arcade picks feature compact rounds and instant restarts so you can step away cleanly when break time ends."),
        ],
        "faq": [
            ("Do these unblocked browser games require downloads or plugins?", "No. BTW game lists HTML5 browser games that open directly in your browser without downloading software from our site."),
            ("Can I play these games on a Chromebook?", "Most picks work on desktop and Chromebook Chrome browsers, though individual game availability still depends on the third-party host and your local network policy."),
            ("Do I need to sign in to play?", "No BTW game account is required. Some individual multiplayer or cloud-save providers offer optional accounts inside their embed."),
        ],
    },
    {
        "slug": "browser-games-for-school",
        "pillar": "play-style",
        "target_keyword": "classroom friendly browser games for school breaks",
        "title": "Best Browser Games for School Breaks",
        "description": "Discover quick browser games for school breaks on BTW game, featuring puzzle, trivia, math, and casual picks with simple controls and short rounds.",
        "h1": "Best classroom-friendly browser games for school breaks",
        "intro": "Selected for short study breaks, clean rules, and quick browser restarts without heavy setup. Always follow your school, teacher, or family rules about when games are allowed.",
        "related_categories": ["Puzzle", "Casual", "Word & Trivia", "Sports", "Cooking"],
        "is_generic_hub": True,
        "selectors": {
            "categories": ["Puzzle", "Casual", "Word & Trivia", "Sports", "Cooking"],
            "exclude_regex": [r"\bhorror\b", r"\bzombie\b", r"\bgun\b", r"\bsniper\b", r"\bkill\b", r"\bblood\b"],
        },
        "sections": [
            ("Short rounds that fit between classes", "Look for games with single-screen levels, clear win states, and instant retries so a 5-minute break stays 5 minutes."),
            ("Calmer genres over loud shooters", "Word puzzles, logic challenges, cooking timers, and arcade sports avoid loud gore or long cutscenes and play comfortably even with sound muted."),
        ],
        "faq": [
            ("Are these games suitable for school breaks?", "They are lighter puzzle, word, cooking, sports, and casual picks, though students should always follow local school guidelines and age rules."),
            ("Can these games be played with the sound muted?", "Yes. Puzzle, trivia, cooking, and arcade casual titles rely on clear visual cues and work smoothly on mute."),
            ("Do I need to install an app on a school laptop?", "No. Every game opens in the web browser without installing software from BTW game."),
        ],
    },
    {
        "slug": "quick-games",
        "pillar": "play-style",
        "target_keyword": "5 minute quick browser games for work breaks",
        "title": "Best 5-Minute Quick Browser Games",
        "description": "Play fast-loading quick browser games on BTW game built for 5-minute breaks, instant restarts, simple controls, and compact rounds with no downloads.",
        "h1": "Best 5-minute quick browser games for short breaks",
        "intro": "Built for coffee breaks, study pauses, and waiting rooms: these games teach their controls in under ten seconds and deliver a complete, replayable round in just a few minutes.",
        "related_categories": ["Runner", "Parkour", "Action", "Arcade", "Puzzle"],
        "is_generic_hub": True,
        "selectors": {
            "categories": ["Runner", "Parkour", "Arcade", "Puzzle"],
            "tags": ["arcade", "avoid", "obstacle", "one button", "casual"],
        },
        "sections": [
            ("Zero-tutorial startup", "The best 5-minute games use one-screen rules—jump, dodge, match, or steer—so you spend your break playing instead of reading menus."),
            ("Clean stopping points", "Level-based runners, arcade score chasers, and compact puzzles give natural stopping points after every run."),
        ],
        "faq": [
            ("What makes a browser game good for a 5-minute break?", "Fast loading, immediate controls, short rounds under three minutes, and instant restart without long login screens."),
            ("Which quick game genres work best?", "Runner and arcade games give fast reflexes, while puzzle and bubble games offer a calmer reset."),
            ("Do quick games save progress?", "Many HTML5 games store progress locally in your browser storage, though clearing browser data can reset saved levels."),
        ],
    },
    {
        "slug": "mobile-browser-games",
        "pillar": "play-style",
        "target_keyword": "touch friendly mobile browser games no app download",
        "title": "Best Mobile Browser Games (No App Needed)",
        "description": "Explore touch-friendly HTML5 mobile browser games on BTW game that play smoothly on phones, tablets, and desktop browsers with no app download.",
        "h1": "Best touch-friendly mobile browser games",
        "intro": "Play directly in Safari or Chrome on iPhone, Android, and tablets without filling up device storage. These picks favor tap, swipe, and drag controls that feel natural on touchscreens.",
        "related_categories": ["Casual", "Puzzle", "Match & Merge", "Cooking", "Idle & Clicker"],
        "is_generic_hub": True,
        "selectors": {
            "tags": ["mobile", "touch", "casual", "puzzle", "idle"],
            "categories": ["Casual", "Puzzle", "Match & Merge", "Cooking", "Idle & Clicker"],
            "require_keyword": True,
        },
        "sections": [
            ("Tap and drag controls over complex keyboards", "Match-3, merge, cooking, clicker, and touch-tagged casual games avoid multi-key WASD combos that feel cramped on phone screens."),
            ("Tips for smoother mobile play", "Rotate your phone to landscape when a game prompts for a wider stage, and use the Fullscreen button on supported browsers."),
        ],
        "faq": [
            ("Do I need to install anything from the App Store or Google Play?", "No. These HTML5 games launch directly inside your mobile web browser with zero app installation."),
            ("Do all browser games work identically on every phone?", "Not every embed supports portrait mode or older mobile browsers. Check each game's controls and compatibility notes before starting."),
            ("Why use mobile browser games instead of native apps?", "They save storage space, start in seconds, and let you try several titles without creating accounts."),
        ],
    },
    {
        "slug": "no-download-games",
        "pillar": "play-style",
        "target_keyword": "instant play no download html5 browser games",
        "title": "Best No-Download HTML5 Browser Games",
        "description": "Play free no-download browser games directly on BTW game with instant HTML5 access across action, puzzle, racing, and sports—no installer needed.",
        "h1": "Best instant-play no-download browser games",
        "intro": "Skip gigabyte launchers and account walls. Every game here opens right inside your browser tab so you can test three or four styles in minutes and stick with your favorite.",
        "related_categories": ["Action", "Puzzle", "Racing", "Sports", "Simulation"],
        "is_generic_hub": True,
        "selectors": {
            "tags": ["html5", "free online game", "3d", "casual"],
            "categories": ["Action", "Puzzle", "Racing", "Sports", "Simulation"],
        },
        "sections": [
            ("Why no-download browser games save time", "Instant HTML5 embeds remove installers, patch downloads, and launcher logins—ideal on shared computers, Chromebooks, or quick breaks."),
            ("Best genres to sample first", "Try 3D racing for arcade speed, puzzle or solitaire for focus, or simulation and tycoon titles for longer progression loops."),
        ],
        "faq": [
            ("What is a no-download game?", "A no-download game runs directly in your web browser using HTML5/WebGL rather than requiring a local installer file."),
            ("Are no-download games really free?", "Yes. Games listed on BTW game are free-to-play browser titles supported by standard web ads."),
            ("What browser works best for 3D no-download games?", "Up-to-date Chrome, Edge, Firefox, or Safari with hardware acceleration enabled delivers the smoothest frame rates."),
        ],
    },
    {
        "slug": "two-player-games",
        "pillar": "play-style",
        "target_keyword": "2 player browser games on one keyboard wasd arrows",
        "title": "Best 2-Player Games on One Keyboard",
        "description": "Play free 2-player and local multiplayer browser games with a friend on one keyboard (WASD + Arrow keys) or online at BTW game—no download needed.",
        "h1": "Best 2-player browser games on one keyboard",
        "intro": "Challenge a friend sitting right next to you on a single laptop or Chromebook. These local 2-player and versus browser games pair simple split-keyboard controls (typically WASD vs Arrow keys) with fast head-to-head rounds.",
        "related_categories": ["Two Player", "Multiplayer", "Sports", "Racing"],
        "selectors": {
            "title_regex": [r"\b2\s*player", r"\btwo\s*player", r"\b1-?4\s*player", r"\bduel\b", r"\brandom\b"],
            "tags": ["2 player", "two player", "local multiplayer"],
            "categories": ["Two Player"],
            "require_keyword": True,
        },
        "sections": [
            ("Shared-keyboard controls (WASD + Arrow keys)", "Most local 2-player browser games assign WASD + Space/F to Player 1 and Arrow keys + Enter/Shift to Player 2—check the Controls card on each game page before kickoff."),
            ("Best picks for quick rivalries", "Physics sports duels (like Soccer Random and Ragdoll Football), stickman arena battles, and split-screen car races deliver instant laughs in under two minutes."),
        ],
        "faq": [
            ("Can two people play on one keyboard?", "Yes. Many two-player games on BTW game use split-keyboard controls such as WASD for Player 1 and Arrow keys for Player 2."),
            ("Do 2-player browser games work on a Chromebook?", "Yes, as long as both players have room on the keyboard. Plugging in one external keyboard can make duels even more comfortable."),
            ("Are there online multiplayer picks too?", "Yes. Several titles here also include online lobbies or AI bots when you want to practice solo."),
        ],
    },
    {
        "slug": "io-games",
        "pillar": "play-style",
        "target_keyword": "free io multiplayer arena browser games online",
        "title": "Best Free .io Multiplayer Browser Games",
        "description": "Jump into fast-paced free .io browser games on BTW game featuring instant multiplayer lobbies, competitive arena action, and zero downloads.",
        "h1": "Best free .io multiplayer browser games",
        "intro": ".io games drop you straight into live multiplayer arenas with minimal UI, clear growth or survival loops, and instant one-click respawns—all directly inside your browser.",
        "related_categories": ["io Games", "Multiplayer", "Action", "Shooter"],
        "selectors": {
            "title_regex": [r"\.io\b", r"\bio\b"],
            "tags": ["io", "io games", "multiplayer", "arena"],
            "categories": ["io Games"],
            "require_keyword": True,
        },
        "sections": [
            ("Why .io games stay addictive", "Every match starts on equal footing: gather resources, climb the live leaderboard, outplay rivals, and respawn in seconds if you get knocked out."),
            ("Quick tips for your first 60 seconds", "Test your mouse aim and fullscreen toggle right away, farm safely near the arena edge early on, and learn escape routes before picking fights with top-ranked players."),
        ],
        "faq": [
            ("What are .io games?", ".io games are lightweight browser-based multiplayer arena games built for instant matchmaking, simple controls, and fast restarts."),
            ("Do .io games require an account?", "You can browse and join matches without a BTW game account. Some individual .io servers offer optional accounts to save skins or stats."),
            ("How do I play .io games in fullscreen?", "Click the Fullscreen button right below the game frame on BTW game (or use the in-game fullscreen icon) for wider arena visibility."),
        ],
    },
    {
        "slug": "one-hand-mouse-only-games",
        "pillar": "play-style",
        "target_keyword": "mouse only browser games play with one hand",
        "title": "Best Mouse-Only One-Hand Browser Games",
        "description": "Play free mouse-only browser games with one hand on BTW game—click, drag, and aim through puzzles, clickers, and arcade picks with no keyboard needed.",
        "h1": "Best mouse-only browser games to play with one hand",
        "intro": "Need a game you can play smoothly with just a mouse or laptop trackpad? Every pick in this collection uses click, hold, drag, or point-and-aim controls—no complex WASD keyboard gymnastics required.",
        "related_categories": ["Casual", "Puzzle", "Idle & Clicker", "Match & Merge"],
        "selectors": {
            "tags": ["mouse", "point and click", "clicker", "one button"],
            "text_regex": [r"\bmouse[- ]?only\b", r"\bpoint[- ]and[- ]click\b", r"\bone[- ]button\b", r"\bleft[- ]click\b"],
            "exclude_regex": [r"\b2\s*player\b", r"\btwo\s*player\b"],
            "require_keyword": True,
        },
        "sections": [
            ("Built for trackpads and relaxed desk play", "Whether you are drinking coffee, resting one hand, or browsing on a laptop trackpad, mouse-only games keep every action on a single pointer."),
            ("Top one-hand sub-styles to try", "Try point-and-click puzzles for calm thinking, clicker and tycoon games for background progress, or one-button timing games for quick reflexes."),
        ],
        "faq": [
            ("Do these browser games really work with just a mouse?", "Yes. These picks are tagged for mouse, clicker, or one-button play so you can control gameplay with clicks, drags, or pointer movement."),
            ("Are mouse-only games good on a laptop trackpad?", "Most click, puzzle, merge, and card titles work effortlessly on trackpads; fast aim shooters may feel better with an external mouse."),
            ("Can I play one-hand games on mobile too?", "Many mouse-only HTML5 games translate single clicks directly into screen taps on phones and tablets."),
        ],
    },
    {
        "slug": "cozy-relaxing-browser-games",
        "pillar": "play-style",
        "target_keyword": "cozy relaxing browser games no download",
        "title": "Best Cozy & Relaxing Browser Games",
        "description": "Unwind with free cozy and relaxing browser games on BTW game—color sorting, merge gardens, makeover salons, and calm puzzles with zero stress.",
        "h1": "Best cozy and relaxing browser games to unwind",
        "intro": "No jump scares, no sweaty leaderboards, and no downloads. This relaxing browser collection brings together color sorting, gentle merge chains, farm builders, makeup studios, and low-pressure puzzles.",
        "related_categories": ["Casual", "Match & Merge", "Puzzle", "Beauty", "Dress Up", "Cooking"],
        "selectors": {
            "tags": ["relaxing", "cozy", "coloring", "makeup", "dress up", "merge", "sorting", "farm"],
            "title_regex": [r"\bsort\b", r"\bmerge\b", r"\bcolor(?:ing)?\b", r"\bmakeup\b", r"\bspa\b", r"\bfashion\b", r"\bcozy\b", r"\bfarm\b", r"\bgarden\b"],
            "exclude_regex": [r"\bzombie\b", r"\bhorror\b", r"\bshoot", r"\bsniper\b", r"\bkill\b", r"\bwar\b", r"\bcombat\b", r"\bdead\b"],
            "require_keyword": True,
        },
        "sections": [
            ("Low-pressure loops designed for unwinding", "Color-sort bottles, cozy merge farms, and creative makeover games give steady visual satisfaction without punishing timers."),
            ("Great with podcasts or muted audio", "Because cozy puzzle and merge mechanics rely on visual patterns, they pair smoothly with background music, podcasts, or quiet study breaks."),
        ],
        "faq": [
            ("What are the most relaxing browser games without timers?", "Color sorting puzzles, merge farm games, dress-up studios, and classic solitaire let you play entirely at your own pace."),
            ("Are cozy games on BTW game free to play?", "Yes. Every game opens directly in your browser without paying or downloading an app from BTW game."),
            ("Do relaxing browser games work on phones and tablets?", "Yes—sorting, merging, and styling games use simple taps and drags that feel natural on touchscreens."),
        ],
    },

    # ------------------------------------------------------------------
    # Pillar 2: Racing, Stunt & Action Sub-Genres (7 pages)
    # ------------------------------------------------------------------
    {
        "slug": "drift-car-games-online",
        "pillar": "action-racing",
        "target_keyword": "free 3d drift car games online no download",
        "title": "Best Free 3D Drift Car Games Online",
        "description": "Play 50+ free 3D drift car games online at BTW game—master handbrake turns, tire smoke combos, and tuned street cars in your browser with no download.",
        "h1": "Best free 3D drift car games online",
        "intro": "Slide sideways through hairpin corners, chain drift multipliers, and tune rear-wheel-drive sports cars right inside your browser. These picks range from realistic 3D tuning sims to one-button arcade drifters.",
        "related_categories": ["Racing", "Driving", "Sports"],
        "selectors": {
            "title_regex": [r"\bdrift"],
            "tags": ["drift", "drifting"],
            "text_regex": [r"\bdrift(?:ing)?\b"],
            "require_keyword": True,
        },
        "sections": [
            ("Realistic 3D drift sims vs arcade one-button drift", "Choose titles like Drift Hunters 2, Drift King, and Burnout Drift 3 for full manual steering, handbrake control, and car upgrades—or pick Drift Boss for instant one-click cornering."),
            ("Keyboard drifting tips for higher combos", "Tap Spacebar lightly to initiate a slide before the apex, feather A/D (or Left/Right arrows) instead of holding full lock, and keep throttle steady on exit to protect your score multiplier."),
        ],
        "faq": [
            ("What are the best free drift car games to play in a browser?", "Top browser drift picks on BTW game include Drift Hunters 2, Drift King, Drift Boss, Burnout Drift 3, and Drift Runner 3D."),
            ("What keys are used to drift in browser car games?", "Most 3D drift games use WASD or Arrow keys to steer and accelerate, plus Spacebar for the handbrake and C to switch camera views."),
            ("Do 3D drift games need a download?", "No. Every WebGL/HTML5 drift game here loads directly in Chrome, Edge, Firefox, or Safari without installing an executable."),
        ],
    },
    {
        "slug": "truck-driving-simulator-games",
        "pillar": "action-racing",
        "target_keyword": "free truck driving simulator browser games online",
        "title": "Best Free Truck Driving Simulator Games",
        "description": "Play free 3D truck driving simulator and monster truck games online at BTW game—haul heavy cargo, climb snowy offroad hills, and park big rigs in browser.",
        "h1": "Best free truck driving simulator games online",
        "intro": "Take the wheel of heavy cargo semis, snowy mountain haulers, tow trucks, and off-road monster trucks directly in your web browser. Ideal for fans of Euro/American truck routes and physics hill climbs.",
        "related_categories": ["Driving", "Racing", "Parking", "Simulation"],
        "selectors": {
            "title_regex": [r"\btruck\b", r"\bsemi\b", r"\bcargo\b", r"\btow\b"],
            "tags": ["truck", "monster truck"],
            "text_regex": [r"\btruck\b", r"\bmonster truck\b", r"\bcargo truck\b"],
            "require_keyword": True,
        },
        "sections": [
            ("Cargo hauling sims vs monster truck arenas", "Pick American Truck Car Driving, Offroad Cargo Transport Truck, or Truck Driver: Snowy Roads for realistic weight transfer and tight corners—or switch to Monster Truck Demolition for pure arcade chaos."),
            ("Tips for controlling heavy trailers", "Brake earlier before steep downhill bends, take wide arcs around highway turns so your trailer clears guardrails, and use interior or overhead camera toggles when backing into loading bays."),
        ],
        "faq": [
            ("Can I play 3D truck driving simulators free in my browser?", "Yes. BTW game hosts 40+ HTML5 truck games covering cargo hauling, snowy offroad deliveries, and monster truck climbs with no download."),
            ("What controls do browser truck simulators use?", "Most truck simulators use WASD or Arrow keys for steering and throttle, Spacebar for the brake, and C for camera angles."),
            ("Are there monster truck stunt games included too?", "Yes. This guide mixes realistic highway/offroad cargo simulators with monster truck hill-climb and arena games."),
        ],
    },
    {
        "slug": "3d-car-stunt-ramp-games",
        "pillar": "action-racing",
        "target_keyword": "free 3d car stunt mega ramp browser games",
        "title": "Best 3D Car Stunt & Mega Ramp Games",
        "description": "Launch supercars off sky-high mega ramps and crash arenas in free 3D car stunt browser games on BTW game—instant WebGL action with zero downloads.",
        "h1": "Best free 3D car stunt and mega ramp games",
        "intro": "Hit boost pads, clear impossible sky loops, and test realistic crash physics in open 3D stunt parks. Every game opens directly in your browser with instant vehicle switching and quick respawns.",
        "related_categories": ["Racing", "Driving", "Action"],
        "selectors": {
            "title_regex": [r"\bstunt\b", r"\bramp\b", r"\bcrash\b", r"\bderby\b", r"\bflip\b.*car"],
            "tags": ["stunt", "car stunt", "ramp", "derby"],
            "text_regex": [r"\bmega ramp\b", r"\bcar stunt\b", r"\bstunt car\b", r"\bderby crash\b"],
            "exclude_regex": [r"\bbike\b", r"\bmoto\b", r"\btruck\b"],
            "require_keyword": True,
        },
        "sections": [
            ("Open stunt sandboxes vs sky mega-ramp tracks", "Titles like Crazy Stunt Cars, RCC Stunt Cars, and Derby Crash 4 let you roam free-play arenas with loops and ramps, while Mega Lamba Ramp focuses on precision high-speed jumps."),
            ("How to land clean flips without wrecking", "Line up straight before hitting nitro boost, adjust pitch mid-air with W/S or Up/Down keys when supported, and tap R to reset instantly if you land upside down."),
        ],
        "faq": [
            ("What are the best free 3D car stunt games online?", "Standout picks include Crazy Stunt Cars, Crazy Stunt Cars 2, RCC Stunt Cars, Derby Crash 4, and Mega Lamba Ramp."),
            ("Do 3D WebGL car stunt games work on laptops?", "Yes. Modern Chrome, Edge, and Safari handle WebGL 3D stunt arenas smoothly when hardware acceleration is enabled."),
            ("Are there multiplayer car stunt lobbies?", "Yes—games like Crazy Stunt Cars Multiplayer let you drive and jump in shared online stunt arenas."),
        ],
    },
    {
        "slug": "bike-and-moto-stunt-games",
        "pillar": "action-racing",
        "target_keyword": "free dirt bike and motorcycle stunt games online",
        "title": "Best Dirt Bike & Moto Stunt Games Online",
        "description": "Ride dirt bikes, BMX trials, and 3D motorcycles in free bike stunt browser games on BTW game—pull backflips, clear obstacle courses, no download needed.",
        "h1": "Best free dirt bike and motorcycle stunt games online",
        "intro": "Balance front and rear wheels over explosive ramps, steep dirt hills, and high-speed highway traffic. From side-scrolling Moto X3M trials to 3D street racing, every bike game runs right in your browser.",
        "related_categories": ["Racing", "Driving", "Parkour", "Sports"],
        "selectors": {
            "title_regex": [r"\bbike\b", r"\bmoto\b", r"\bmotorcycle\b", r"\bbmx\b", r"\bdirt ?bike\b", r"\bwheelie\b"],
            "tags": ["bike", "motorcycle", "moto", "bmx", "dirt bike"],
            "text_regex": [r"\bmotorcycle\b", r"\bdirt bike\b", r"\bbmx\b", r"\bmoto x3m\b"],
            "require_keyword": True,
        },
        "sections": [
            ("Side-scrolling physics trials vs 3D moto racers", "Side-view trials like Moto X3M 4 Winter, Moto Maniac, and Dirt Bike Mad Skills reward smooth mid-air flips for time bonuses, while Moto Road Rash 3D puts you in fast traffic weaving."),
            ("How to avoid flipping onto your helmet", "Lean slightly back before hitting tall ramps, feather the brake in mid-air to match the landing slope angle, and let the rear tire touch down a split second before the front wheel."),
        ],
        "faq": [
            ("Are Moto X3M style dirt bike games free on BTW game?", "Yes. You can play Moto X3M 4 Winter, Moto Maniac, Dirt Bike Mad Skills, Obby Bike Trials, and 40+ bike games free in your browser."),
            ("What keys control lean and balance in bike stunt games?", "W/Up accelerates, S/Down brakes or reverses, and A/D or Left/Right leans the rider backward or forward for flips and smooth landings."),
            ("Do bike games work on Chromebook?", "Yes. Side-scrolling HTML5 bike trials are lightweight and run smoothly on Chromebook keyboards."),
        ],
    },
    {
        "slug": "stickman-games-online",
        "pillar": "action-racing",
        "target_keyword": "free stickman fighting and parkour games online",
        "title": "Best Free Stickman Games Online",
        "description": "Play 70+ free stickman games online on BTW game—stickman war strategy, ragdoll arena fights, parkour runs, and sniper challenges with zero downloads.",
        "h1": "Best free stickman fighting, war, and parkour games",
        "intro": "Minimalist stick figures make for some of the tightest combat, funniest ragdoll knockouts, and fastest parkour levels on the web. Jump into classic Stick War strategy, 1-4 player arena brawls, and rooftop parkour.",
        "related_categories": ["Action", "Parkour", "Shooter", "Strategy", "Two Player"],
        "selectors": {
            "title_regex": [r"\bstickman\b", r"\bstick\b"],
            "tags": ["stickman", "stick"],
            "text_regex": [r"\bstickman\b"],
            "require_keyword": True,
        },
        "sections": [
            ("Four classic stickman sub-styles in one place", "Command armies in Stick War and Stickman World War, duel friends in Stickman Battle 1-4 Players, sprint rooftops in Stickman Parkour, or test aim in The Spear Stickman."),
            ("Why stickman browser games load so fast", "Clean vector and low-poly character art keeps file sizes small and frame rates high—even during chaotic multi-unit battles on school laptops."),
        ],
        "faq": [
            ("Can I play Stick War and stickman fighting games without Flash?", "Yes. All stickman titles listed on BTW game run as HTML5/WebGL browser embeds with no Flash plugin required."),
            ("Are there 2-player stickman games?", "Yes—titles such as Stickman Battle 1-4 Players and stickman duel games support shared-keyboard matches with friends."),
            ("Which stickman game is best for quick 5-minute sessions?", "Stickman Parkour, The Spear Stickman, and Stick Fighter 3D offer instant rounds under two minutes."),
        ],
    },
    {
        "slug": "zombie-survival-shooter-games",
        "pillar": "action-racing",
        "target_keyword": "free 3d zombie survival shooter browser games",
        "title": "Best Zombie Survival & Shooter Games",
        "description": "Survive undead waves in 60+ free 3D zombie shooter and survival browser games on BTW game—unlock weapons, defend bases, and play with no download.",
        "h1": "Best free 3D zombie survival and shooter browser games",
        "intro": "Hold the barricade, upgrade your arsenal between waves, and outrun relentless undead hordes directly in your browser. Covers 3D first-person zombie shooters, blocky survival arenas, and armored road-smashers.",
        "related_categories": ["Shooter", "Survival", "Horror", "Action"],
        "selectors": {
            "title_regex": [r"\bzombie"],
            "tags": ["zombie", "zombies"],
            "text_regex": [r"\bzombie"],
            "require_keyword": True,
        },
        "sections": [
            ("FPS wave shooters vs survival crafting and driving", "Go straight into 3D gunplay with Zombies Shooter and Masked Forces Zombie Survival, build defenses in ZombieCraft.io, or plow through hordes in Zombie Drive Survivor."),
            ("Survival tips for higher waves", "Keep moving in wide circles so runners cannot corner you, reload during wave breaks instead of mid-sprint, and aim for headshots early to conserve heavy ammo for boss waves."),
        ],
        "faq": [
            ("What are the best free zombie shooter games in a browser?", "Popular picks include Zombies Shooter: Part 2, ZombieCraft.io, Realistic Zombie Survival Warfare, and Masked Forces Zombie Survival."),
            ("Do 3D zombie games need a gaming PC?", "No. Browser-based WebGL shooters are tuned for standard laptops and desktops using a mouse and WASD keyboard controls."),
            ("Are there multiplayer zombie survival games?", "Yes—titles like ZombieCraft.io and Zombie Hunters Online feature online survival modes."),
        ],
    },
    {
        "slug": "ragdoll-physics-sandbox-games",
        "pillar": "action-racing",
        "target_keyword": "funny ragdoll physics sandbox browser games online",
        "title": "Best Ragdoll & Physics Sandbox Games",
        "description": "Play free funny ragdoll physics and sandbox browser games on BTW game—archery duels, hilarious knockouts, crash sandboxes, and wacky 2-player sports.",
        "h1": "Best funny ragdoll and physics sandbox browser games",
        "intro": "Unpredictable momentum, wobbly limbs, and slapstick collisions make ragdoll physics games endlessly replayable. Experiment in open ragdoll sandboxes, aim bow shots in Ragdoll Archers, or laugh through 2-player physics sports.",
        "related_categories": ["Action", "Casual", "Arcade", "Two Player", "Simulation"],
        "selectors": {
            "title_regex": [r"\bragdoll\b", r"\bsandbox\b", r"\bphysics\b", r"\bflip\b"],
            "tags": ["ragdoll", "physics", "sandbox"],
            "text_regex": [r"\bragdoll\b", r"\bphysics[- ]based\b"],
            "require_keyword": True,
        },
        "sections": [
            ("Open chaos sandboxes vs skill-based physics duels", "Experiment freely in Last Play: Ragdoll Sandbox and No Pain No Gain, or test precision timing in Ragdoll Archers and Ragdoll Football 2 Players."),
            ("Why ragdoll games are perfect for quick laughs", "Even failed attempts look hilarious—making physics games some of the easiest picks to share with friends on one screen."),
        ],
        "faq": [
            ("What are the funniest ragdoll browser games?", "Ragdoll Archers, Playground Man! Ragdoll Show!, Last Play: Ragdoll Sandbox, and Ragdoll Football 2 Players are crowd favorites."),
            ("Can I play ragdoll physics games with two players?", "Yes. Several ragdoll fighting and sports picks support 2-player local matches on one keyboard."),
            ("Do physics sandbox games require downloads?", "No. All physics and ragdoll games here run directly inside your browser."),
        ],
    },

    # ------------------------------------------------------------------
    # Pillar 3: Puzzle, Escape, Cooking & Classics (6 pages)
    # ------------------------------------------------------------------
    {
        "slug": "prison-and-room-escape-games",
        "pillar": "puzzle-classics",
        "target_keyword": "free prison escape and escape room browser games",
        "title": "Best Prison Escape & Escape Room Games",
        "description": "Play 70+ free prison escape, escape room, and obby breakout browser games on BTW game—solve clues, dodge guards, and break out with no download.",
        "h1": "Best free prison escape and escape room browser games",
        "intro": "Outsmart patrol guards, hunt hidden keys, and clear high-stakes obby obstacle courses to reach freedom. This hub combines classic point-and-click room escapes with fast 3D prison breakouts and 2-player jail escapes.",
        "verdict_angle": "free prison break, jail escape, 2-player breakout, and clue-hunting escape room games that launch directly in desktop and Chromebook browsers",
        "related_categories": ["Adventure", "Puzzle", "Obby", "Horror", "Parkour"],
        "selectors": {
            "title_regex": [r"\bescape\b", r"\bjailbreak\b", r"\bprison\b"],
            "tags": ["escape", "prison"],
            "text_regex": [r"\bescape room\b", r"\bprison escape\b", r"\bjailbreak\b"],
            "require_keyword": True,
        },
        "sections": [
            ("Action prison breakouts vs clue-hunting escape rooms", "Jump into Jailbreak Prison Escape, Noob Miner: Escape From Prison, and Escape From Prison Multiplayer for stealth and parkour—or pick Scary Horror Escape Room for classic puzzle clues."),
            ("Escape tips when you get stuck", "Inspect room corners for interactive props, watch guard patrol rhythms for two full cycles before sprinting, and look for vents or switch panels above eye level."),
        ],
        "faq": [
            ("What are the best free prison escape games in a browser?", "Top picks include Jailbreak Prison Escape, Escape From Prison Multiplayer, Noob Miner 2: Escape From Prison, and Obby prison breakouts."),
            ("Are there puzzle-only escape room games without jump scares?", "Yes. Several adventure and point-and-click escape games focus purely on logic clues and locked-door puzzles."),
            ("Can I play prison escape games on a Chromebook?", "Yes. Both 2D point-and-click escapes and lightweight 3D obby breakouts run directly in Chrome."),
        ],
    },
    {
        "slug": "papas-cooking-restaurant-games",
        "pillar": "puzzle-classics",
        "target_keyword": "free papas cooking restaurant games online no flash",
        "title": "Best Papa's Cooking & Restaurant Games",
        "description": "Play free Papa's cooking games and restaurant time-management browser games on BTW game—bake donuts, build tacos, serve rush orders with no Flash needed.",
        "h1": "Best free Papa's cooking and restaurant browser games",
        "intro": "Take customer orders, master grill and fryer timers, and build towering toppings during the lunch rush—all playable in modern browsers without Flash. Features classic Papa's Gameria favorites alongside fast food and bakery sims.",
        "related_categories": ["Cooking", "Management", "Simulation", "Casual"],
        "selectors": {
            "title_regex": [r"\bpapa'?s\b", r"\bcook(?:ing)?\b", r"\bpizza\b", r"\bburger\b", r"\bbaker(?:ia|y)?\b", r"\brestaurant\b", r"\bcafe\b", r"\bsushi\b", r"\bkitchen\b", r"\bchef\b"],
            "tags": ["cooking", "restaurant", "papa's"],
            "text_regex": [r"\bpapa'?s\b", r"\brestaurant\b", r"\bcooking\b"],
            "exclude_regex": [r"\bmerge\b", r"\btycoon\b", r"\bfactory\b"],
            "require_keyword": True,
        },
        "sections": [
            ("Classic Papa's Gameria station workflow", "Games like Papa's Donuteria, Papa's Taco Mia, Papa's Scooperia, Papa's Sushiria, and Papa's Bakeria reward multitasking across Order, Cook, and Build stations to earn big tips and upgrades."),
            ("How to keep 100% customer scores during rush hour", "Start long bake/fry items before taking the next order, invest early tips into cooking alarms and boosters, and center toppings neatly for maximum build scores."),
        ],
        "faq": [
            ("Can I play Papa's cooking games online without Flash?", "Yes. BTW game hosts playable browser versions of Papa's Donuteria, Papa's Taco Mia, Papa's Scooperia, Papa's Sushiria, Papa's Bakeria, and more without requiring Adobe Flash."),
            ("Do Papa's restaurant games work with just a mouse?", "Yes. Every station—taking orders, cooking, slicing, and plating—is controlled smoothly with simple mouse clicks and drags."),
            ("Are there other restaurant management games besides Papa's?", "Yes—Food Truck Chef, Fast Food Rush, Pizza Maker, and cafe simulators offer fast-paced cooking challenges too."),
        ],
    },
    {
        "slug": "free-solitaire-and-mahjong-games",
        "pillar": "puzzle-classics",
        "target_keyword": "free solitaire and mahjong games online no download",
        "title": "Best Free Solitaire & Mahjong Games Online",
        "description": "Play 50+ free classic Solitaire, FreeCell, and Mahjong tile-matching games online on BTW game—clean boards, crisp cards, and zero downloads required.",
        "h1": "Best free Solitaire and Mahjong games online",
        "intro": "Enjoy timeless card and tile classics right in your browser with readable layouts and zero clutter. Switch between Klondike Solitaire, FreeCell, Spider-style stacks, and classic Mahjong Solitaire tile boards.",
        "related_categories": ["Mahjong & Card", "Puzzle", "Casual"],
        "selectors": {
            "title_regex": [r"\bsolitaire\b", r"\bmahjong", r"\bfreecell\b", r"\bklondike\b"],
            "tags": ["solitaire", "mahjong", "mahjongg", "card"],
            "text_regex": [r"\bsolitaire\b", r"\bmahjong"],
            "require_keyword": True,
        },
        "sections": [
            ("Classic Klondike & FreeCell vs Mahjong tile matching", "Choose Solitaire Classic or FreeCell when you want strategic card sequencing, or open Mahjongg Solitaire and Mahjong Mania for soothing visual tile-pair clearing."),
            ("Winning strategies for Solitaire and Mahjong", "In Solitaire, prioritize uncovering face-down columns over rushing cards to foundation piles. In Mahjong, clear tall central stacks and edge-blocking tiles first to avoid deadlocks."),
        ],
        "faq": [
            ("Are Solitaire and Mahjong games completely free on BTW game?", "Yes. You can play classic Solitaire, FreeCell, and Mahjong Solitaire directly in your browser without paying or registering."),
            ("Can I play Solitaire and Mahjong on a tablet or phone?", "Yes. Card taps and tile matching work cleanly on touchscreens as well as desktop mice."),
            ("What is the difference between Mahjong Solitaire and traditional Mahjong?", "Mahjong Solitaire is a single-player tile-matching puzzle where you clear matching free pairs from a layered layout—ideal for calm solo breaks."),
        ],
    },
    {
        "slug": "brain-teaser-logic-puzzle-games",
        "pillar": "puzzle-classics",
        "target_keyword": "free brain teaser logic puzzle games for adults",
        "title": "Best Brain Teaser & Logic Puzzle Games",
        "description": "Challenge your mind with free brain teaser, logic, chess, word, and math puzzle browser games on BTW game—smart daily workouts with no download.",
        "h1": "Best free brain teaser and logic puzzle games online",
        "intro": "Give your brain a focused workout in five minutes or an hour. This collection gathers chess, Wordle-style word puzzles, crosswords, math grids, Bloxorz spatial logic, and clever riddle challenges.",
        "related_categories": ["Puzzle", "Word & Trivia", "Strategy", "Mahjong & Card"],
        "selectors": {
            "title_regex": [r"\bchess\b", r"\bsudoku\b", r"\b2048\b", r"\bwordle\b", r"\bcrossword\b", r"\btrivia\b", r"\bquiz\b", r"\bmath\b", r"\blogic\b", r"\bbrain\b", r"\bmemory\b", r"\bbloxorz\b", r"\bcheckers\b"],
            "tags": ["brain teaser", "logic", "brain", "math", "chess", "word", "trivia", "sudoku"],
            "exclude_regex": [r"\.io\b", r"\bstickman\b", r"\brunner\b", r"\bbrainrot\b"],
            "require_keyword": True,
        },
        "sections": [
            ("Word, number, spatial, and strategy brain workouts", "Rotate between Chess Master for deep tactics, Wordle and Image Crossword for vocabulary, Math Push for number logic, and Detective IQ for lateral-thinking riddles."),
            ("Ideal for adults and students alike", "Every puzzle here plays quietly with mouse or keyboard input, requires zero reflexes, and rewards careful planning over speed."),
        ],
        "faq": [
            ("What are the best free logic puzzle games for adults in a browser?", "Chess Master, Bloxorz, Wordle, Image Crossword, Detective IQ, and Math Push offer strong daily logic challenges with zero setup."),
            ("Do brain teaser games work without time pressure?", "Most chess, word, crossword, and spatial logic puzzles let you think as long as you need before making a move."),
            ("Can students use these puzzles for math and vocabulary practice?", "Yes—math grids, word games, trivia, and chess are popular classroom-friendly picks during free periods."),
        ],
    },
    {
        "slug": "idle-clicker-tycoon-games",
        "pillar": "puzzle-classics",
        "target_keyword": "free idle clicker tycoon browser games online",
        "title": "Best Free Idle Clicker & Tycoon Games",
        "description": "Build empires and watch numbers climb in 150+ free idle clicker and tycoon browser games on BTW game—play Capybara Clicker, Idle Breakout, and more.",
        "h1": "Best free idle clicker and tycoon browser games",
        "intro": "Turn simple clicks into automated factories, airlines, cinemas, and unstoppable upgrade loops. Idle and tycoon browser games are perfect when you want satisfying progression you can check between tasks.",
        "related_categories": ["Idle & Clicker", "Management", "Simulation", "Casual"],
        "selectors": {
            "title_regex": [r"\bidle\b", r"\bclicker\b", r"\btycoon\b"],
            "tags": ["idle", "clicker", "tycoon", "incremental"],
            "text_regex": [r"\bidle\b", r"\bclicker\b", r"\btycoon\b"],
            "require_keyword": True,
        },
        "sections": [
            ("Pure clickers vs business management tycoons", "Start with Capybara Clicker, Idle Breakout, or Spacebar Clicker for rapid multiplier dopamine—or manage fleets and venues in Idle Airline Tycoon and Idle Cinema Tycoon."),
            ("Smart upgrade order for faster scaling", "Prioritize passive income-per-second upgrades over raw click power once your first automation tier unlocks, and prestige when multiplier growth slows down."),
        ],
        "faq": [
            ("What are the most popular idle clicker games on BTW game?", "Player favorites include Capybara Clicker, Idle Breakout, Spacebar Clicker, Idle Airline Tycoon, and Dig Tycoon."),
            ("Do idle browser games save progress when I close the tab?", "Most HTML5 idle games save automatically in browser localStorage as long as you use the same browser and avoid incognito mode."),
            ("Can I play idle clicker games with just a mouse?", "Yes—nearly every clicker and tycoon game is 100% mouse-controlled."),
        ],
    },
    {
        "slug": "bubble-shooter-and-match-3-games",
        "pillar": "puzzle-classics",
        "target_keyword": "free bubble shooter and match 3 browser games",
        "title": "Best Bubble Shooter & Match-3 Games Online",
        "description": "Pop colorful chains and clear tile boards in 100+ free bubble shooter, match-3, and block blast browser games on BTW game with instant no-download play.",
        "h1": "Best free bubble shooter and match-3 browser games",
        "intro": "Aim bank shots off the wall to drop massive bubble clusters, combine three matching tiles, or clear wooden block boards for huge combo streaks. Fast to learn and endlessly soothing on desktop or mobile.",
        "related_categories": ["Match & Merge", "Puzzle", "Arcade", "Casual"],
        "selectors": {
            "title_regex": [r"\bbubble\b", r"\bmatch[- ]?3\b", r"\btile match\b", r"\bblock blast\b", r"\bjewel\b", r"\bgem\b", r"\bwood block\b"],
            "tags": ["bubble shooter", "match 3", "match-3", "jewel", "bubble"],
            "text_regex": [r"\bbubble shooter\b", r"\bmatch[- ]?3\b", r"\btile match\b"],
            "exclude_regex": [r"\bmerge\b", r"\btea\b", r"\bdalgona\b", r"\bshooter\b.*space"],
            "require_keyword": True,
        },
        "sections": [
            ("Bank-shot bubble shooters vs tile & block matchers", "Choose Bubble Shooter Pro, Bubble Woods, or Bubble Spinner for angled arcade shots—or play Tile Match, Block Blast, and Wood Block Jam for strategic board clearing."),
            ("High-score tips for bubble and match-3 boards", "In bubble shooters, aim for the top anchor bubbles to drop entire hanging clusters at once. In match-3 and block puzzles, keep the center open so large 3x3 shapes never get stranded."),
        ],
        "faq": [
            ("Are classic bubble shooter games free to play without downloading?", "Yes. Bubble Shooter Pro, Bubble Woods, Bubble Spinner, and 100+ matching games launch instantly in your browser."),
            ("Do bubble shooter and match-3 games work on mobile phones?", "Yes. Tap-to-aim and drag-to-match controls feel natural on both phones and desktop mice."),
            ("Which match-3 games are best for short 5-minute breaks?", "Bubble Woods (60-second rounds), Bubble Shooter Pop, and Block Blast deliver quick, replayable score chases."),
        ],
    },
    # ------------------------------------------------------------------
    # Pillar 4: Games Like Popular Hits (7 high-intent alternative hubs)
    # ------------------------------------------------------------------
    {
        "slug": "games-like-slope",
        "pillar": "alternatives",
        "target_keyword": "games like slope and run 3 unblocked browser",
        "title": "Best Games Like Slope & Run 3 Online",
        "description": "Play free browser games like Slope and Run 3 on BTW game—fast 3D reflex runners, neon ball rollers, and instant-restart HTML5 tunnels with no download.",
        "h1": "Best games like Slope and Run 3 online",
        "intro": "Love the high-speed neon reflex rush of Slope and Run 3? These free HTML5 browser runners deliver instant restarts, tight keyboard steering, and escalating obstacle tunnels with zero download.",
        "verdict_angle": "fast-loading 3D reflex runners and geometric obstacle courses that replicate Slope's speed and instant-restart loop on desktop and Chromebooks",
        "related_categories": ["Runner", "Parkour", "Arcade"],
        "selectors": {
            "title_regex": [r"\bslope\b", r"\brun\b", r"\bwave\b", r"\btunnel\b", r"\brush\b", r"\bsurf", r"\bdash\b", r"geometry"],
            "tags": ["runner", "endless", "avoid", "obstacle", "3d", "arcade", "speed"],
            "categories": ["Runner", "Parkour", "Arcade"],
            "exclude_regex": [r"billiard", r"\bpool\b", r"soccer", r"basketball", r"2048"],
        },
        "sections": [
            ("What makes a great Slope alternative", "The best games like Slope keep startup under five seconds, pair simple Left/Right or one-button steering with clean visual contrast, and let you restart immediately after a crash."),
            ("Choosing between 3D tunnels and 2D reflex runners", "Pick Run 3 or 3D ball runners for depth perception and gravity flips, or jump into Space Waves and Geometry Dash when you want strict one-button rhythm precision."),
        ],
        "faq": [
            ("What are the best free browser games like Slope?", "Run 3, Space Waves, Geometry Dash, and fast-paced 3D ball and tunnel runners on BTW game deliver the closest high-speed reflex feel with zero downloads."),
            ("Do these Slope alternatives work on school Chromebooks?", "Yes, all picks run in standard HTML5 browser embeds without installers, though access still depends on local school network rules."),
            ("Can I play games like Slope with just arrow keys or one hand?", "Most runner and wave alternatives here use Left/Right arrows, A/D, or single-button Spacebar/mouse controls."),
        ],
    },
    {
        "slug": "games-like-papas-pizzeria",
        "pillar": "alternatives",
        "target_keyword": "games like papas pizzeria free online cooking",
        "title": "Best Games Like Papa's Pizzeria Online",
        "description": "Play free browser games like Papa's Pizzeria on BTW game—Papa Louie sequels, burger and bakery time-management sims, and cozy restaurant games.",
        "h1": "Best games like Papa's Pizzeria online",
        "intro": "Craving the multi-station order juggling of Papa's Pizzeria? Play official-style Papa's sequels plus free browser restaurant, bakery, and food-truck time-management games right in your tab.",
        "verdict_angle": "mouse-friendly multi-station cooking and restaurant time-management games with clear order tickets, upgrade loops, and no Flash required",
        "related_categories": ["Cooking", "Simulation", "Casual"],
        "selectors": {
            "title_regex": [r"papa'?s", r"\bpizza\b", r"\bburger\b", r"\bcook", r"\bchef\b", r"\bbaker", r"\bcafe\b", r"\brestaurant", r"\bdonut", r"\bsushi\b"],
            "tags": ["cooking", "food", "restaurant", "time management", "papa", "serving"],
            "categories": ["Cooking", "Simulation"],
        },
        "sections": [
            ("Why players love Papa's-style cooking games", "Taking orders, prepping toppings, watching timers, and earning tips for shop upgrades creates a satisfying rhythm that works effortlessly with just a mouse."),
            ("Start with Papa Louie sequels, then branch out", "Begin with Papa's Donuteria and Papa's Freezeria for the closest multi-station feel, then try burger shops, sushi bars, and cafe tycoon sims."),
        ],
        "faq": [
            ("Which browser games are most similar to Papa's Pizzeria?", "Papa's Donuteria, Papa's Freezeria, and browser restaurant time-management games on BTW game share the exact order-prep-serve-upgrade loop."),
            ("Do Papa's cooking alternatives still need Flash?", "No. Every cooking game listed on BTW game runs in modern HTML5 without Flash plugins."),
            ("Can I play these cooking games with only a mouse or trackpad?", "Yes. Virtually all cooking and restaurant sims in this collection are designed for point-and-click mouse or touch controls."),
        ],
    },
    {
        "slug": "games-like-bloxd-io",
        "pillar": "alternatives",
        "target_keyword": "games like bloxd io and minecraft in browser",
        "title": "Best Games Like Bloxd.io & Minecraft Online",
        "description": "Play free browser games like Bloxd.io and Minecraft on BTW game—voxel building, multiplayer survival, parkour lobbies, and instant-play .io worlds.",
        "h1": "Best games like Bloxd.io and Minecraft online",
        "intro": "Want voxel crafting, BedWars, island survival, or instant multiplayer lobbies without installing a launcher? These free HTML5 games like Bloxd.io open straight in your browser.",
        "verdict_angle": "no-download multiplayer survival, voxel building, and .io arena games that run smoothly on standard desktop and Chromebook browsers",
        "related_categories": ["Survival", "IO Games", "Adventure", "Parkour"],
        "selectors": {
            "title_regex": [r"bloxd", r"craft", r"voxel", r"mine", r"tribal", r"surviv", r"\.io\b", r"\bio$"],
            "tags": ["minecraft", "voxel", "survival", "multiplayer", "io", "crafting", "sandbox"],
            "categories": ["Survival", "IO Games", "Adventure"],
        },
        "sections": [
            ("Instant voxel & survival worlds without launchers", "Browser survival and .io sandboxes skip multi-gigabyte updates so you can jump into gathering, building, or PvP matches with friends in seconds."),
            ("Survival crafting vs. fast PvP arenas", "Choose Tribals.io and voxel survival games for longer base-building sessions, or Smash Karts and .io brawlers when you only have 5 minutes."),
        ],
        "faq": [
            ("What are the best free browser games like Bloxd.io?", "Tribals.io, voxel crafting sandboxes, multiplayer .io survival games, and parkour lobbies on BTW game offer the closest instant-play experience."),
            ("Do I need a Minecraft account or download to play?", "No. Every pick runs directly in your web browser with zero desktop installer required from BTW game."),
            ("Which Bloxd.io alternatives run best on a Chromebook?", "Lightweight .io survival and parkour games with adjustable render distance run smoothest on school or budget Chromebooks."),
        ],
    },
    {
        "slug": "games-like-stick-war",
        "pillar": "alternatives",
        "target_keyword": "games like stick war free browser strategy",
        "title": "Best Games Like Stick War Online",
        "description": "Play free browser games like Stick War on BTW game—stickman army battles, lane strategy, archery duels, and tower defense games with no download.",
        "h1": "Best games like Stick War online",
        "intro": "Enjoy commanding stickman armies, upgrading archers and spearmen, and defending your base? These free HTML5 games like Stick War combine tactical wave battles with snappy browser controls.",
        "verdict_angle": "lane-based army strategy, stickman combat, and tower defense browser games with meaningful upgrade trees and zero downloads",
        "related_categories": ["Strategy", "Tower Defense", "Action", "Shooter"],
        "selectors": {
            "title_regex": [r"stick", r"\bwar\b", r"clash", r"archer", r"kingdom", r"defense", r"army", r"castle"],
            "tags": ["stickman", "strategy", "tower defense", "war", "upgrade"],
            "categories": ["Strategy", "Tower Defense"],
            "exclude_regex": [r"battle royale", r"holey"],
        },
        "sections": [
            ("Economy, unit counters, and direct control", "Great Stick War alternatives balance gold/resource generation with unit counters—letting you combine front-line tanks, ranged archers, and base upgrades."),
            ("From army RTS to physics stickman combat", "Play Tiny Clash and tower defense games for tactical lane control, or jump into Ragdoll Archers when you want direct bow-and-arrow skill shots."),
        ],
        "faq": [
            ("What are the best free browser games like Stick War?", "Tiny Clash, Ragdoll Archers, stickman battle games, and lane-based tower defense titles on BTW game capture the same tactical progression loop."),
            ("Are these Stick War alternatives playable with just a mouse?", "Yes. Most strategy, squad-merging, and tower defense games in this collection play comfortably with mouse-only controls."),
            ("Do these strategy games save campaign progress?", "Most HTML5 strategy games store campaign progress in local browser storage on the same device."),
        ],
    },
    {
        "slug": "games-like-drift-hunters",
        "pillar": "alternatives",
        "target_keyword": "games like drift hunters 3d browser car",
        "title": "Best Games Like Drift Hunters Online",
        "description": "Play free browser games like Drift Hunters on BTW game—3D drift simulators, highway racers, car tuning games, and one-button drifting with no download.",
        "h1": "Best games like Drift Hunters online",
        "intro": "Looking for realistic 3D tire smoke, rear-wheel drifting, and unlockable cars right in Chrome? These free HTML5 games like Drift Hunters cover track drifting, highway racing, and city sandboxes.",
        "verdict_angle": "3D browser drifting, highway racing, and stunt-driving titles with responsive keyboard handling and upgradeable garages",
        "related_categories": ["Racing", "Driving"],
        "selectors": {
            "title_regex": [r"drift", r"racing", r"driver", r"car", r"highway", r"rally", r"turbo", r"gt\b", r"speed"],
            "tags": ["drift", "car", "racing", "driving", "3d", "tuning"],
            "categories": ["Racing", "Driving"],
        },
        "sections": [
            ("Sim-style drifting vs. arcade speed", "Pick Racing Limits and Real City Driver for high-speed traffic weaving and open-city stunts, or Drift Boss for one-button isometric cornering."),
            ("Tips for smoother 3D browser driving", "Enable hardware acceleration in Chrome or Edge and tap Spacebar briefly to initiate drifts rather than holding handbrake through the whole corner."),
        ],
        "faq": [
            ("What are the closest browser games to Drift Hunters?", "Racing Limits, Real City Driver, Drift Boss, and 3D street-drifting titles on BTW game offer the best mix of car upgrades and responsive handling."),
            ("Do these 3D driving games require a graphics card?", "No dedicated GPU is required—modern Chrome, Edge, or Safari with WebGL enabled runs them directly in the tab."),
            ("Which Drift Hunters alternative works best with one hand?", "Drift Boss uses a single mouse button or Spacebar, making it the easiest one-hand drifting pick."),
        ],
    },
    {
        "slug": "games-like-geometry-dash",
        "pillar": "alternatives",
        "target_keyword": "games like geometry dash free online platformer",
        "title": "Best Games Like Geometry Dash Online",
        "description": "Play free browser games like Geometry Dash on BTW game—one-button rhythm platformers, neon wave challenges, and fast-retry HTML5 obstacle courses.",
        "h1": "Best games like Geometry Dash online",
        "intro": "Hooked on Geometry Dash's instant-retry precision and one-button timing? These free HTML5 rhythm platformers, wave dodgers, and spike-jumping gauntlets launch immediately in your browser.",
        "verdict_angle": "one-button precision platformers and wave-mode reflex games with zero-lag restarts and escalating stage difficulty",
        "related_categories": ["Platformer", "Arcade", "Runner", "Parkour"],
        "selectors": {
            "title_regex": [r"geometry", r"geometr", r"wave", r"dash", r"jump", r"neon", r"spike", r"run 3"],
            "tags": ["platformer", "one button", "rhythm", "avoid", "obstacle", "arcade"],
            "categories": ["Platformer", "Arcade", "Runner"],
            "exclude_regex": [r"2048", r"billiard", r"\bpool\b"],
        },
        "sections": [
            ("Why wave and one-button games scratch the same itch", "Space Waves and Geometry Jump isolate the purest timing mechanics—micro-taps, spike jumps, and beat-synced obstacles—so every failed attempt resets in under a second."),
            ("Keyboard vs. mouse timing", "Many desktop players find Spacebar or Up Arrow slightly crisper than a laptop trackpad for rapid consecutive jumps."),
        ],
        "faq": [
            ("What is the best free browser game like Geometry Dash?", "Space Waves, Geometry Jump, and Run 3 on BTW game deliver the closest one-button precision and instant-restart platforming."),
            ("Can I play these Geometry Dash alternatives on mobile?", "Yes. One-button tap controls translate naturally to phone and tablet touchscreens."),
            ("Do I need to download anything to play?", "No. All picks launch directly inside your browser via HTML5 with no installer."),
        ],
    },
    {
        "slug": "games-like-2048",
        "pillar": "alternatives",
        "target_keyword": "games like 2048 free number merge puzzle",
        "title": "Best Games Like 2048 & Number Merge Online",
        "description": "Play free browser games like 2048 on BTW game—number merging, tile sliders, Sudoku, and minimalist brain puzzles with zero timers and no download.",
        "h1": "Best games like 2048 and number merge puzzles",
        "intro": "Love the clean, untimed spatial strategy of 2048? These free HTML5 number-merging, tile-sliding, and logic puzzles offer calm, mute-friendly brain breaks right in your browser.",
        "verdict_angle": "untimed, mute-friendly number merge, tile-matching, and grid logic puzzles that play smoothly with arrow keys or one-hand mouse/touch",
        "related_categories": ["Match & Merge", "Puzzle", "Mahjong & Card"],
        "selectors": {
            "title_regex": [r"2048", r"merge", r"number", r"sudoku", r"block", r"tile", r"match", r"tetris", r"hexa", r"sort"],
            "tags": ["merge", "puzzle", "math", "logic", "numbers", "block", "match 3"],
            "categories": ["Match & Merge", "Puzzle"],
        },
        "sections": [
            ("Minimalist rules, deep replayability", "Like 2048, the best grid and merge puzzles take five seconds to learn but reward forward planning, corner discipline, and clean board management."),
            ("Great for quiet study or office breaks", "Zero sudden sound effects and untimed turns make number-merge, Sudoku, and block-fitting puzzles easy to pause at any moment."),
        ],
        "faq": [
            ("What are the best free browser games like 2048?", "Number-merge sliders, block puzzles, Classic Sudoku, and Mahjongg Solitaire on BTW game offer the same clean, untimed logic satisfaction."),
            ("Can I play these 2048 alternatives on my phone?", "Yes. Swipe and tap controls make grid-merge and logic puzzles ideal for mobile browsers."),
            ("Are these puzzles free and ad-light?", "Yes, every puzzle opens free in the browser without requiring a BTW game account or download."),
        ],
    },
]

GEO_STATIC_PAGES = TRUST_STATIC_PAGES + [f"/best/{item['slug']}" for item in BEST_PAGE_DEFINITIONS]


def build_quick_verdict(definition, selected_games):
    """Build a concise, citation-ready TL;DR verdict naming Top 3 verified picks."""
    top_titles = [
        str(game.get("title") or "").strip()
        for game in (selected_games or [])[:3]
        if str(game.get("title") or "").strip()
    ]
    angle = definition.get("verdict_angle") or f"free HTML5 {definition['title'].lower()} that launch instantly in desktop, Chromebook, and mobile browsers with no download"
    if len(top_titles) >= 3:
        picks_phrase = f"{top_titles[0]}, {top_titles[1]}, and {top_titles[2]}"
    elif top_titles:
        picks_phrase = " and ".join(top_titles)
    else:
        picks_phrase = "our top verified picks below"
    return (
        f"Quick Verdict: Start with {picks_phrase} for {angle}. "
        f"Every title on this page ({len(selected_games)} curated picks) runs free in-browser with no BTW game account or installer required."
    )

BEST_PAGE_BY_SLUG = {item["slug"]: item for item in BEST_PAGE_DEFINITIONS}


def score_game_for_collection(game, definition, matches_category_fn=None):
    """Return relevance score (0 = no match, >=10 = strong topical match)."""
    selectors = definition.get("selectors") or {}
    title = str(game.get("title") or "").lower()
    slug = str(game.get("slug") or "").lower()
    tags = [str(tag).strip().lower() for tag in (game.get("tags") or []) if str(tag).strip()]
    tags_str = " ".join(tags)
    desc = str(game.get("description") or "").lower()

    for pat in selectors.get("exclude_regex", []):
        if re.search(pat, title) or re.search(pat, slug) or re.search(pat, tags_str):
            return 0

    score = 0
    title_hit = False
    for pat in selectors.get("title_regex", []):
        if re.search(pat, title) or re.search(pat, slug):
            score += 20
            title_hit = True

    for tag in selectors.get("tags", []):
        if tag in tags:
            score += 7

    for pat in selectors.get("text_regex", []):
        if re.search(pat, tags_str):
            score += 5
        elif re.search(pat, desc):
            score += 2

    selector_categories = selectors.get("categories") or []
    if selector_categories and matches_category_fn is not None:
        if any(matches_category_fn(game, category) for category in selector_categories):
            score += 4 if selectors.get("require_keyword") else 8

    if selectors.get("require_keyword") and score < 7:
        return 0

    return score + (5 if title_hit else 0)


def select_collection_games(games, definition, matches_category_fn, popularity_fn, normalize_slug_fn, limit=36):
    """Select up to `limit` verified games ordered by relevance tier + popularity."""
    scored = []
    for game in games:
        score = score_game_for_collection(game, definition, matches_category_fn)
        if score > 0:
            # Tier 3 = direct title/slug keyword hit; Tier 2 = multi-tag/text hit; Tier 1 = single tag/category hit
            tier = 3 if score >= 25 else (2 if score >= 12 else 1)
            scored.append((tier, popularity_fn(game), score, game))

    scored.sort(key=lambda item: (item[0], item[1], item[2]), reverse=True)
    selected = [item[3] for item in scored[:limit]]

    if len(selected) < 18 and not (definition.get("selectors") or {}).get("require_keyword"):
        seen = {normalize_slug_fn(game.get("slug")) for game in selected}
        for game in sorted(games, key=popularity_fn, reverse=True):
            slug = normalize_slug_fn(game.get("slug"))
            if slug not in seen:
                selected.append(game)
                seen.add(slug)
            if len(selected) >= limit:
                break

    return selected[:limit]


def collections_for_category(category_name, limit=6):
    """Return long-tail /best/* definitions aligned with a category page."""
    target = str(category_name or "").strip().lower()
    specific = []
    generic = []
    for item in BEST_PAGE_DEFINITIONS:
        related = [c.lower() for c in item.get("related_categories", [])]
        if target in related:
            if item.get("is_generic_hub"):
                generic.append(item)
            else:
                specific.append(item)
    return (specific + generic)[:limit]


def collections_for_game(game, matches_category_fn, limit=3):
    """Return 1-3 specific long-tail /best/* hubs that genuinely feature this game."""
    candidates = []
    for item in BEST_PAGE_DEFINITIONS:
        if item.get("is_generic_hub"):
            continue
        score = score_game_for_collection(game, item, matches_category_fn)
        if score >= 7:
            candidates.append((score, item))
    candidates.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in candidates[:limit]]
