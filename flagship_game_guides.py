"""Hand-crafted original strategy guides for 25 flagship BTW game titles.

Designed to add genuine, game-specific information gain (concrete mechanics,
common mistakes, device fit, and curated internal alternatives) so flagship
detail pages stand out from thin third-party embeds in Google and AI search.
"""

FLAGSHIP_GAME_GUIDES = {
    "racing-limits": {
        "verdict": "Racing Limits stands out among browser highway racers for its tight two-way traffic drafting, manual gear shifting option, and four distinct modes (Carrier, Infinite, Against Time, and Free Mode).",
        "pro_tips": [
            "Stay in the oncoming lane during Infinite and Against Time runs: near-misses above 100 km/h chain combo multipliers that fund engine and brake upgrades much faster than safe cruising.",
            "Upgrade brakes and handling right after your first top-speed boost—high-tier cars accelerate faster than traffic gaps open, so short stopping distance saves more runs than raw horsepower.",
            "Use the hood or bumper camera in dense highway traffic to judge narrow gaps between trucks cleanly without your rear spoiler blocking the lane ahead.",
        ],
        "common_mistake": "Holding nitro through blind curves or multi-truck walls; save short nitro bursts for straightaways right after clearing a staggered truck pair.",
        "best_for": "Desktop keyboard players (WASD / Arrows) looking for 5–10 minute high-speed highway runs.",
        "alternatives": [
            ("real-city-driver", "Open-map city cruising and stunt ramps instead of highway traffic weaving."),
            ("drift-hunters", "Track-based rear-wheel drifting and deep suspension tuning."),
            ("drift-boss", "One-button corner drifting when you want single-hand arcade control."),
        ],
    },
    "stick-war": {
        "verdict": "Stick War blends classic lane-based RTS economy with direct single-unit control, letting you mine gold, counter enemy compositions, and manually snipe or kite key threats.",
        "pro_tips": [
            "Open almost every campaign stage with 4–6 Miners before massing combat units; a strong gold economy lets you replace Archidons and Speartons nonstop once the mid-game clash begins.",
            "Take direct manual control of an Archidon to land headshots on enemy Magikill and Giants—manual aim deals dramatically more effective DPS than AI auto-fire.",
            "Toggle between Garrison and Attack stances to bait enemy waves into your castle archers before counter-pushing while their front line is depleted.",
        ],
        "common_mistake": "Spamming Swordwrath into heavy Spearton walls without ranged support; pair Speartons in front with 6+ Archidons behind to melt armored waves.",
        "best_for": "Strategy fans on desktop or Chromebook who enjoy 10–15 minute campaign missions.",
        "alternatives": [
            ("tiny-clash", "Fast squad-merging tactical battles with shorter rounds."),
            ("ragdoll-archers", "Physics-driven bow duels if you love manual archery headshots."),
            ("monster-survivors", "Action-oriented horde survival with rapid upgrade builds."),
        ],
    },
    "real-city-driver": {
        "verdict": "Real City Driver offers a wide-open 3D urban sandbox with stunt ramps, traffic, and multiple unlockable supercars—ideal for relaxed free-roam driving without strict lap timers.",
        "pro_tips": [
            "Line up jump ramps straight and release throttle slightly right before landing so your car does not bounce sideways into buildings.",
            "Test each unlocked car's drift angle on wide avenues first; lighter sports cars snap faster around 90-degree corners while heavier coupes hold steadier lines over ramps.",
            "Use handbrake taps (Space) only to initiate sharp city turns, then feather acceleration to exit cleanly without spinning out.",
        ],
        "common_mistake": "Flooring full throttle through tight intersections; easing off for half a second before turning keeps your speed higher through the apex.",
        "best_for": "Free-roam 3D car fans on Chrome or Edge with hardware acceleration enabled.",
        "alternatives": [
            ("racing-limits", "Structured highway traffic modes with cash upgrades and time trials."),
            ("drift-hunters", "Dedicated drift scoring tracks with custom turbo and camber tuning."),
            ("smash-karts", "Multiplayer 3D kart arena chaos with weapons and power-ups."),
        ],
    },
    "bloxd-io": {
        "verdict": "Bloxd.io delivers instant-load voxel parkour, BedWars, survival, and creative lobbies directly in the browser—making it one of the strongest no-download alternatives to Minecraft multiplayer.",
        "pro_tips": [
            "In BloxdHop and EvilTower parkour lobbies, use sprint-jump rhythm on 3-block gaps and land near the far edge of each block to keep momentum into the next leap.",
            "In BedWars, prioritize wool bridging and a stone pickaxe early so you can contest mid emeralds before opponents lock down their bed with obsidian.",
            "Lower render distance in the in-game settings menu if you play on a school or budget Chromebook to keep frame rates locked during crowded PvP fights.",
        ],
        "common_mistake": "Building straight flat bridges in BedWars without stepping up one block periodically—high ground makes it far easier to knock rushing players into the void.",
        "best_for": "Chromebook and desktop multiplayer fans wanting instant voxel PvP or parkour.",
        "alternatives": [
            ("tribals-io", "First-person browser survival crafting with resource gathering and base building."),
            ("smash-karts", "Fast 3-minute multiplayer browser arena matches with zero setup."),
            ("run-3", "Single-player gravity-shifting 3D tunnel parkour."),
        ],
    },
    "space-waves": {
        "verdict": "Space Waves takes the iconic wave-mode zig-zag mechanic from rhythm platformers and breaks it into 33 color-coded levels ranging from beginner green corridors to brutal red gauntlets.",
        "pro_tips": [
            "Use short, rhythmic taps rather than long holds in narrow horizontal tunnels—micro-taps keep your arrow centered with far less over-correction.",
            "Clear all green and yellow levels first to build muscle memory for 45-degree angle timing before attempting orange or red cogwheel sections.",
            "Watch one full beat ahead of your arrow tip instead of staring directly at the icon; your brain needs ~0.3 seconds to react to sudden vertical spikes.",
        ],
        "common_mistake": "Panicking and holding the button too long after clearing a tight squeeze, which slams the arrow straight into the ceiling.",
        "best_for": "One-button reflex players on mouse, Spacebar, or touchscreen.",
        "alternatives": [
            ("geometry-dash", "Full rhythm-platformer stages with jumps, ships, and portals."),
            ("run-3", "3D rotating-tunnel reflex runner with dozens of unlockable stages."),
            ("drift-boss", "One-button timing precision in an isometric drifting format."),
        ],
    },
    "papas-pizzeria": {
        "verdict": "Papa's Pizzeria is the blueprint for browser time-management cooking: balancing order tickets, topping symmetry, oven bake timers, and clean slice geometry under rising lunch-rush pressure.",
        "pro_tips": [
            "Always drop pizzas into the oven as early as possible and prep the next customer's toppings while pies are baking—oven wait time is the real bottleneck.",
            "Place toppings evenly across the exact quarters requested on the ticket; symmetry scores higher tips than rushing an uneven pile.",
            "Cut slices straight through the center crosshair at the exact slice count requested (4, 6, or 8)—even a slightly off-center cut docks your cutting score.",
        ],
        "common_mistake": "Waiting at the Order Station until a pizza finishes baking; bounce back to the Topping Station immediately so 2–3 pies are always cycling through the oven.",
        "best_for": "Mouse-only desktop and Chromebook players who enjoy cozy but brisk multitasking.",
        "alternatives": [
            ("papas-donuteria", "Adds frying, glazing, and powdered toppings for deeper multi-station combos."),
            ("papas-freezeria", "Focuses on sundae layering and blend-meter timing."),
            ("cookie-mania", "Relaxed sweet-themed puzzle matching for calmer breaks."),
        ],
    },
    "papas-donuteria": {
        "verdict": "Papa's Donuteria expands the classic Papa Louie loop with dough cutting, dual-side frying, filling injection, and glaze drizzling—rewarding players who batch-prep orders cleanly.",
        "pro_tips": [
            "Flip donuts the moment the fry timer hits the halfway tick so both sides cook evenly without burning while you decorate another ticket.",
            "Buy the Fry Booster and Doorbell upgrades first with your early tips; knowing when a new customer arrives prevents missed waiting-score points.",
            "Apply drizzle in smooth, continuous sweeps across the full donut width rather than short jerky strokes to max out presentation points.",
        ],
        "common_mistake": "Overcrowding the fryer with four mismatched orders at once without checking which donuts need filling versus ring cutouts.",
        "best_for": "Time-management fans who want a slightly deeper sequel to Papa's Pizzeria.",
        "alternatives": [
            ("papas-pizzeria", "The streamlined classic focused on pizza toppings, baking, and slicing."),
            ("papas-freezeria", "Ice-cream sundae blending and topping timing."),
            ("idle-supermarket-tycoon", "Store management with idle progression instead of manual cooking."),
        ],
    },
    "papas-freezeria": {
        "verdict": "Papa's Freezeria trades ovens for blenders and layered sundaes, making it one of the most approachable, visually satisfying time-management cooking games on the web.",
        "pro_tips": [
            "Watch the mix-meter color bands closely—pulling the cup right in the center of the target zone earns near-100% Mix scores and bigger tips.",
            "Buy Blender Boosters and Mix Alarms early so you can take new orders while two sundaes blend simultaneously without over-mixing.",
            "Center your whipped cream and syrup pours directly over the cup rim before dropping cherries or cookies symmetrically on top.",
        ],
        "common_mistake": "Forgetting a cup on the blender while taking a Closer's order; always check the blender bar before stepping back to the Order Station.",
        "best_for": "Casual mouse players seeking colorful, low-stress multitasking.",
        "alternatives": [
            ("papas-pizzeria", "Classic four-station pizza shop time management."),
            ("papas-donuteria", "Fast-paced frying, filling, and glazing combos."),
            ("capybara-clicker", "Lighthearted progression when you want zero timer pressure."),
        ],
    },
    "chrome-dino": {
        "verdict": "The classic Chrome Dinosaur Game strips endless running down to pure jump-and-duck rhythm, accelerating smoothly across day/night cycles with instant zero-latency restarts.",
        "pro_tips": [
            "Focus your eyes near the right third of the screen rather than on the T-Rex itself so you spot clustered cacti and mid-height pterodactyls earlier.",
            "Tap the Down Arrow mid-air to fast-fall immediately after clearing a cactus—this is essential above 1,000 points when obstacles spawn closer together.",
            "Duck under mid-height pterodactyls instead of jumping over them; ducking keeps you grounded and ready for the next cactus cluster.",
        ],
        "common_mistake": "Doing full-height jumps over single small cacti at high speed, which leaves you airborne when the very next obstacle arrives.",
        "best_for": "1-to-3 minute keyboard micro-breaks on any laptop or Chromebook.",
        "alternatives": [
            ("run-3", "3D space-tunnel running with wall-gravity shifts and stage progression."),
            ("subway-surfers-winter", "Three-lane endless runner with hoverboards and coin upgrades."),
            ("space-waves", "One-button reflex dodging with 33 handcrafted levels."),
        ],
    },
    "slice-master": {
        "verdict": "Slice Master is a tactile one-button knife-flipping arcade game where clean rhythmic taps chain slices, dodge pink hazards, and aim for high multiplier targets at the finish wall.",
        "pro_tips": [
            "Time your jumps so the blade lands flat-edge down onto wide stacks—double-tapping too quickly flips the handle downward and stalls momentum.",
            "At the end-of-level bonus wall, aim slightly below the highest multiplier slot so the knife's natural downward arc sticks cleanly into the top bonus.",
            "Save coins for new blades only after mastering consistent bonus-wall hits, since multiplier zones generate far more currency than mid-stage coins.",
        ],
        "common_mistake": "Spamming clicks over long gaps, which rotates the knife unpredictably into pink obstacles or spikes.",
        "best_for": "One-hand mouse or mobile tap sessions lasting 2–5 minutes.",
        "alternatives": [
            ("drift-boss", "One-button timing precision on an endless drifting track."),
            ("space-waves", "Fast one-button zig-zag reflex challenges."),
            ("capybara-clicker", "Relaxed one-hand mouse progression with upgrades."),
        ],
    },
    "capybara-clicker": {
        "verdict": "Capybara Clicker delivers pure dopamine-loop idle progression: rapid manual clicks jump-start your economy while auto-clickers, weather toggles, and ascension multipliers scale output exponentially.",
        "pro_tips": [
            "Prioritize upgrades with the best capybaras-per-second per coin ratio rather than saving too long for a single expensive late-tier unlock.",
            "Click through the 2x multiplier bar early in each prestige run to snowball your first three passive generators in under two minutes.",
            "Ascend as soon as your permanent multiplier noticeably outpaces current earnings—holding off too long slows total growth.",
        ],
        "common_mistake": "Ignoring cheaper early generators once you unlock mid-tier ones; stacking cheap upgrades still contributes steady base income for multipliers.",
        "best_for": "One-hand mouse play or relaxed background progress during study/work breaks.",
        "alternatives": [
            ("slice-master", "Active one-button arcade timing when you want sharper reflexes."),
            ("2048", "Calm, untimed number-merging puzzle for quiet breaks."),
            ("mahjongg-solitaire", "Relaxing tile-matching board clears with no fast clicking."),
        ],
    },
    "mahjongg-solitaire": {
        "verdict": "Mahjongg Solitaire pairs crisp, high-contrast traditional tiles with clean free-tile highlighting, making it a dependable daily brain break with zero clutter.",
        "pro_tips": [
            "Always clear tiles from the highest stacked layers and widest outer edges first—those unlock the most trapped tiles underneath.",
            "When three identical matching tiles are visible, look ahead to pick the pair that opens a blocked tile rather than leaving the third one stranded.",
            "Match Seasons and Flowers opportunistically whenever they block a deep stack, since any two tiles within those bonus sets pair together.",
        ],
        "common_mistake": "Grabbing easy bottom-row pairs first while ignoring tall center pyramids, which frequently leads to an unsolvable endgame.",
        "best_for": "Calm, mute-friendly desktop or tablet puzzle sessions.",
        "alternatives": [
            ("solitaire", "Classic Klondike card sorting for another timeless solo break."),
            ("classic-sudoku", "Pure logical deduction with zero timer stress."),
            ("2048", "Quick spatial number-merging puzzle."),
        ],
    },
    "ragdoll-archers": {
        "verdict": "Ragdoll Archers combines hilarious physics-based stickman archery with tactical stamina management, special arrow pickups, and both solo survival and 2-player local duels.",
        "pro_tips": [
            "Aim slightly above an opponent's head at long range to compensate for arrow arc—headshots deal massive bonus damage and knock armored archers off balance.",
            "Shoot floating apples as soon as they spawn: green apples restore stamina, red apples heal HP, and golden apples replenish both during tough boss waves.",
            "Invest early skull upgrades into Health and Stamina before maxing Damage so you can survive stray ragdoll hits while firing consistently.",
        ],
        "common_mistake": "Drawing full-power shots nonstop until your stamina bar empties, leaving you unable to jump or fire when an armored enemy closes in.",
        "best_for": "Solo physics-shooter fans and 2-player shared-keyboard rivals.",
        "alternatives": [
            ("stick-war", "Army-scale stickman strategy where you can still manually aim Archidons."),
            ("smash-karts", "Fast arena PvP chaos with weapons and power-ups."),
            ("basketball-stars", "Head-to-head 2-player sports duels on one keyboard."),
        ],
    },
    "drift-hunters": {
        "verdict": "Drift Hunters is the benchmark 3D browser drifting simulator—offering 25+ customizable cars, deep camber/brake/turbo tuning, and combo-multiplier tracks that reward smooth, continuous slides.",
        "pro_tips": [
            "Run the Forest or Docks map early to chain wide S-curves safely; keeping a single drift alive past 5x multiplier earns cash far faster than short slides.",
            "Spend your first upgrades on Turbo and Brakes, then shift Brake Balance slightly rearward and add front camber in Tuning for easier drift initiation.",
            "Avoid hitting walls at all costs—even a light scrape cancels your entire active multiplier bank before it converts to cash.",
        ],
        "common_mistake": "Holding full throttle through tight hairpins on stock tires, which spins the rear end past recovery angle and resets your score.",
        "best_for": "Car enthusiasts on desktop Chrome/Edge who love tuning and clean drift chains.",
        "alternatives": [
            ("drift-boss", "Instant one-button isometric drifting with zero tuning menus."),
            ("racing-limits", "High-speed highway traffic racing with manual/auto gears."),
            ("real-city-driver", "Open-world 3D city driving and stunt ramps."),
        ],
    },
    "drift-boss": {
        "verdict": "Drift Boss boils drifting down to a single button—hold to turn right, release to straighten—creating an addictive isometric score-chaser that plays effortlessly with one hand.",
        "pro_tips": [
            "Start holding slightly before the corner edge arrives so your car's rear slides onto the center of the next platform instead of hugging the outer cliff.",
            "Save coins for the Double Score and Car Insurance boosters before cosmetics—Insurance saves deep runs from one misjudged narrow ramp.",
            "On uneven bumps and raised ramps, keep your car centered before hitting the incline because mid-air steering is locked until landing.",
        ],
        "common_mistake": "Waiting until the front bumper reaches the turn before pressing—on narrow late-game platforms, late initiation sends you straight off the edge.",
        "best_for": "One-hand mouse, Spacebar, or phone breaks lasting 2–5 minutes.",
        "alternatives": [
            ("drift-hunters", "Full 3D rear-wheel drifting with car tuning and open tracks."),
            ("slice-master", "One-button arcade timing with knife-flipping physics."),
            ("space-waves", "One-button reflex dodging through geometric corridors."),
        ],
    },
    "run-3": {
        "verdict": "Run 3 turns endless running inside a floating 3D space tunnel where jumping onto any wall rotates gravity—packing dozens of Explore stages, unlockable aliens, and Infinite mode.",
        "pro_tips": [
            "Rotate the tunnel proactively before reaching crumbling tiles so you land on solid side walls rather than gambling on long straight jumps.",
            "Unlock the Skater for speedruns and the Runner or Lizard for forgiving jump control on tricky Explore levels.",
            "Hold Jump longer for high arcs and tap lightly for short hops—controlling jump height is the secret to landing cleanly on single isolated tiles.",
        ],
        "common_mistake": "Trying to stay on the bottom floor of every tunnel instead of rotating onto safer side walls with wider landing strips.",
        "best_for": "Chromebook and desktop players wanting quick-restart 3D platforming.",
        "alternatives": [
            ("space-waves", "Fast geometric reflex dodging with 33 handcrafted levels."),
            ("geometry-dash", "Side-scrolling rhythm platforming with strict jump timing."),
            ("chrome-dino", "Ultra-fast minimalist keyboard runner for 2-minute breaks."),
        ],
    },
    "subway-surfers-winter": {
        "verdict": "Subway Surfers Winter brings snowy rail-surfing, three-lane train dodging, and quick swipe/arrow combos right to the browser with zero app download.",
        "pro_tips": [
            "Stay on top of train roofs whenever possible—high ground gives a clear view of upcoming barriers and lets you drop safely onto open lanes.",
            "Swipe or press Down immediately after a jump to cancel air time and duck under low signs or collect coin lines right after a barrier.",
            "Save hoverboards for high-speed stretches past 15,000 points where a single crash shield preserves your entire multiplier streak.",
        ],
        "common_mistake": "Chasing single risky coins on dead-end train lanes instead of keeping an open escape lane.",
        "best_for": "Quick 3–5 minute arcade runs on desktop arrows or mobile touchscreens.",
        "alternatives": [
            ("run-3", "3D space-tunnel running with rotating wall gravity."),
            ("chrome-dino", "Minimalist high-speed jump-and-duck runner."),
            ("moto-x3m", "Fast obstacle-course bike stunts with quick checkpoints."),
        ],
    },
    "2048": {
        "verdict": "2048 is the gold-standard minimalist number-merging puzzle: four arrow keys, zero timers, and deep positional strategy that rewards keeping your highest tile anchored in one corner.",
        "pro_tips": [
            "Pick one corner (such as bottom-right) and never press the direction that pulls your largest tile out of it unless forced.",
            "Keep your bottom row completely filled with four tiles in descending order (e.g., 512-256-128-64) so horizontal slides never dislodge your anchor.",
            "Build a 'snake' chain from your anchor corner across the bottom row and back along the second row so merges cascade cleanly.",
        ],
        "common_mistake": "Pressing Up (if anchored at the bottom) to grab a quick merge—a random '2' tile spawning in your anchor corner can end the run within 10 moves.",
        "best_for": "Quiet, untimed 5-minute logic breaks on desktop or mobile.",
        "alternatives": [
            ("classic-sudoku", "Pure number logic with 9x9 deduction grids."),
            ("mahjongg-solitaire", "Relaxing spatial tile-matching board clears."),
            ("solitaire", "Timeless solo card strategy with zero time pressure."),
        ],
    },
    "classic-sudoku": {
        "verdict": "Classic Sudoku delivers clean 9x9 number deduction right in the browser with clear cell selection, making it an ideal mute-friendly mental reset between tasks.",
        "pro_tips": [
            "Scan one digit (1 through 9) across all three horizontal and vertical bands at a time—cross-hatching reveals forced single cells fastest.",
            "Use pencil notes selectively on 2-candidate pairs; spotting a naked pair in a row or 3x3 box immediately eliminates those two digits from the rest of the unit.",
            "Whenever a 3x3 box has only two or three empty cells left, check its missing digits against intersecting rows to trigger easy chain placements.",
        ],
        "common_mistake": "Guessing on 50/50 cells early instead of checking hidden singles along columns and boxes—one wrong guess breaks the entire board ten moves later.",
        "best_for": "Focused, sound-off study or work breaks on any device.",
        "alternatives": [
            ("2048", "Fast spatial number-merging puzzle."),
            ("mahjongg-solitaire", "Visual pattern-matching tile puzzle."),
            ("solitaire", "Classic card sorting for a calmer solo session."),
        ],
    },
    "tribals-io": {
        "verdict": "Tribals.io packs full multiplayer island survival—woodcutting, crafting, base building, and clan PvP—into an instant-loading browser tab with no download.",
        "pro_tips": [
            "Gather wood and stone immediately on spawn to craft basic tools and a campfire before venturing inland toward contested resource nodes.",
            "Build a compact starter shelter with a locked door and tool cupboard near trees and rocks so you can bank loot safely between scavenging runs.",
            "Keep food and bandages on your hotbar at all times—hunger and surprise skirmishes drain HP faster than new players expect.",
        ],
        "common_mistake": "Carrying all your harvested stone and metal across the map without banking it first, losing 20 minutes of progress to one ambush.",
        "best_for": "Desktop mouse + WASD players looking for longer multiplayer survival sessions.",
        "alternatives": [
            ("bloxd-io", "Voxel multiplayer with BedWars, survival, and parkour lobbies."),
            ("monster-survivors", "Solo action survival with instant wave-based upgrades."),
            ("smash-karts", "Shorter 3-minute multiplayer arena rounds."),
        ],
    },
    "jailbreak-prison-escape": {
        "verdict": "Jailbreak Prison Escape blends stealth timing, guard-patrol observation, and environmental puzzle solving into tense breakout stages that reward patience over sprinting.",
        "pro_tips": [
            "Watch each guard's full patrol loop before stepping out of cover—most guards pause briefly at turning points, creating a predictable safe window.",
            "Scan cell corners, vents, and desks for keycards or tools before triggering alarms; rushing the exit door without the required item forces a risky backtrack.",
            "Move in short hops from shadow to shadow rather than trying to cross an entire corridor in one sprint.",
        ],
        "common_mistake": "Following directly behind a guard too closely and getting caught when they turn around at the end of their hallway.",
        "best_for": "Escape-room and stealth-puzzle fans on desktop or Chromebook.",
        "alternatives": [
            ("robbery-bob-sneak-room", "Top-down stealth heists with guard patrols and loot paths."),
            ("classic-sudoku", "Pure logic puzzle solving when you want zero stealth tension."),
            ("fireboy-and-watergirl", "Cooperative puzzle-platformer stages with switches and doors."),
        ],
    },
    "monster-survivors": {
        "verdict": "Monster Survivors delivers auto-firing bullet-heaven action directly in the browser: focus purely on kiting waves, scooping XP gems, and combining synergistic weapon evolutions.",
        "pro_tips": [
            "Move in wide circular loops around dense enemy packs so XP gems cluster together—then loop back through the center to level up rapidly.",
            "Focus on maxing 2–3 core weapons early rather than spreading levels thinly across six weak Tier-1 pickups.",
            "Pair one high-knockback defensive weapon with one high-DPS area weapon so bosses cannot corner you during late-minute swarms.",
        ],
        "common_mistake": "Running in a straight line away from enemies, which leaves XP gems scattered behind you and starves your mid-game upgrade curve.",
        "best_for": "One-hand keyboard or mouse-drag action fans wanting 10-minute survival runs.",
        "alternatives": [
            ("stick-war", "Tactical wave battles with army unit management."),
            ("ragdoll-archers", "Physics-based bow survival with boss waves."),
            ("tribals-io", "Open-world multiplayer crafting and survival."),
        ],
    },
    "smash-karts": {
        "verdict": "Smash Karts mixes fast 3D kart handling with arena weapon pickups (rockets, mines, machine guns, invincibility) in punchy 3-minute multiplayer deathmatches.",
        "pro_tips": [
            "Chain item-box routes along the arena perimeter rather than sitting in the center—constant weapons and shields win more fights than raw driving.",
            "Drop mines right behind blind corners or directly on top of popular item-box spawns to score effortless eliminations.",
            "Keep moving and weaving while firing rockets; stationary karts are easy targets for lobbed explosives and snipes.",
        ],
        "common_mistake": "Driving straight into a 4-kart pileup in the middle of the map without a shield or weapon ready.",
        "best_for": "Quick 3-minute multiplayer browser matches with friends or public lobbies.",
        "alternatives": [
            ("bloxd-io", "Multiplayer voxel PvP, BedWars, and parkour lobbies."),
            ("racing-limits", "High-speed highway traffic racing instead of weapon arenas."),
            ("real-city-driver", "Relaxed open-city 3D driving and stunts."),
        ],
    },
    "moto-x3m": {
        "verdict": "Moto X3M is the gold standard of 2D physics stunt-bike platformers—combining explosive obstacle courses, front/backflip time bonuses, and generous mid-level checkpoints.",
        "pro_tips": [
            "Every clean frontflip or backflip shaves 0.5 seconds off your finish timer—squeeze in flips on big air ramps to hit 3-star thresholds.",
            "Pitch your bike slightly nose-up on flat landings and match the exact slope angle on downhill ramps to preserve maximum rolling speed.",
            "Tap Brake briefly right before steep loops or moving saw traps so your bike lines up cleanly instead of bouncing off the rim.",
        ],
        "common_mistake": "Holding Gas nonstop over uneven jumps, which over-rotates the bike onto its helmet right before a checkpoint.",
        "best_for": "Desktop arrow/WASD players who love fast retries and 3-star time trials.",
        "alternatives": [
            ("drift-hunters", "3D car drifting and precision track control."),
            ("run-3", "Fast-retry 3D gravity-tunnel obstacle courses."),
            ("geometry-dash", "High-speed one-button obstacle timing."),
        ],
    },
    "geometry-dash": {
        "verdict": "Geometry Dash turns precision one-button platforming into a pulse-pounding rhythm test—syncing cube jumps, ship flight, and gravity portals directly to the soundtrack.",
        "pro_tips": [
            "Play with audio on whenever possible—jump pads and spike clusters align with musical beats, making timing much easier by ear than by sight alone.",
            "Hold the jump button continuously across multi-stair block sequences instead of tapping each step individually.",
            "In ship mode, use gentle rhythmic taps to hover steadily through narrow corridors rather than long holds that send you bouncing wall-to-wall.",
        ],
        "common_mistake": "Jumping too late on triple-spike clusters; initiate your leap right as your leading edge approaches the first spike base.",
        "best_for": "Rhythm and precision platformer fans on Spacebar, mouse, or touchscreen.",
        "alternatives": [
            ("space-waves", "Pure wave-mode zig-zag levels with 33 difficulty tiers."),
            ("run-3", "3D tunnel platforming with rotating gravity walls."),
            ("moto-x3m", "Physics stunt courses with quick checkpoint retries."),
        ],
    },
}
