# BTW game：2026-11-27 CrazyGames 每周新增200款

## 结果与增量
- 基线：origin/main `837a4a7d11c95eaa27b01cae96b2bf8f37b2c2b0`，开始1983款；全新批次净新增200款，当前2183款，CrazyGames865、Minigame844、其他474。
- 首次命令 `python3 import_crazygames_embed_games.py --limit 200 --discover-categories`；没有resume。扫描175个实际发布分类/标签，868次候选检查；淘汰668：未开放嵌入623、四类身份重复25、缺来源数据19、缺操作说明1。无扫描错误。
- 全部新增明确allowEmbed布尔true；来源ID、标题、slug、iframe四类身份与基线及本批互不重复。保留Playhop过滤及现有旧条目。

## 来源事实与构建
200款保留真实来源、ID、核对时间、完整来源操作说明和设备信息。来源设备标注Desktop200、Android120、iOS72，并非实机验证。全部iframe HTTP200、text/html、HTTPS、无重定向，XFO/CSP frame-ancestors检查通过并保留逐条响应证据。

依次运行generate_static_pages.py --data-file static_html/all_games.json、optimize_seo.py、update_sitemap.py。200张本地320×200 WebP及源/发布图一致，2183个详情页与目录一一对应，更新首页、目录、33分类、FAQ与结构化数据。新增Multiplayer分类，原重定向由实际分类页取代；保留19款退役边缘404及6款sitemap排除。

## 验证记录
- Python语法检查、git diff --check通过。
- 完整构建后重新执行49项回归全部通过：test_seo_repairs、test_crazygames_geo、test_retired_routes、test_catalog_freshness、test_home_grid、test_brand_assets。
- 较早回归与构建重叠读到旧目录导致865!=665数量断言失败；完整构建后顺序重跑已通过，最终结果以regression-tests-final.log为准。
- 增量审计：净增200、旧条目保留且身份/图片未改写；2229个HTML、143197个内部引用、全部canonical、新增来源/完整说明/FAQ/JSON-LD及200张WebP通过。
- sitemap XML/TXT顺序与集合完全一致，共2223条，2177条游戏地址，保留6款排除。
- 浏览器本地首页、目录、Puzzle分类及新增详情通过；可见图片无加载失败。Blooming Gardens已观察到真实游戏启动菜单；CubeCraft与Cannon Balls 3D本地播放器出现提供方Connection issues/加载提示，当前未确认完整可玩；不能把地址/页面检查当作完整试玩。线上播放器观察与部署结果继续保存在运行证据中。没有逐款完整试玩。

## 发布与回滚
所有发布前检查通过后，按SOP合并spike/fullstack和main并正常推送，由既有Cloudflare Pages Git集成发布。对应SHA的部署状态和正式域名目录、200新页/图片、sitemap及canonical在推送后另行验证，不能以push代替部署结果。

必要时revert本次main合并提交并经Pages重新发布。第三方许可、网络与内容可后续变化。

证据目录：/Users/bjit208/.codex/automations/btw-game-200/runs/20261127T010555Z/。

## 新增游戏清单
| 游戏 | slug | 来源 | 来源设备标注 |
| --- | --- | --- | --- |
| CubeCraft: Merge & Battle | cubecraft-merge-battle-uxw | https://www.crazygames.com/game/cubecraft-merge-battle-uxw | Desktop, Android, iOS |
| Craft World | craft-world-building-games | https://www.crazygames.com/game/craft-world-building-games | Desktop |
| ATV Ultimate Offroad | atv-ultimate-offroad | https://www.crazygames.com/game/atv-ultimate-offroad | Desktop |
| Blooming Gardens | blooming-garden | https://www.crazygames.com/game/blooming-garden | Desktop, Android, iOS |
| Car Eats Car: Arctic Adventure | car-eats-car-arctic-adventure | https://www.crazygames.com/game/car-eats-car-arctic-adventure | Desktop, Android |
| Dino Hunting Jurassic World | dino-hunting-jurassic-world | https://www.crazygames.com/game/dino-hunting-jurassic-world | Desktop |
| City Car Driving Simulator: Ultimate 2 | city-car-driving-simulator-ultimate-2 | https://www.crazygames.com/game/city-car-driving-simulator-ultimate-2 | Desktop, Android |
| Gangster Crimes Online 6: Mafia City | gangster-crimes-online-6-mafia-city | https://www.crazygames.com/game/gangster-crimes-online-6-mafia-city | Desktop |
| Goddess Connect | goddess-connect | https://www.crazygames.com/game/goddess-connect | Desktop, Android, iOS |
| Idle Mine: Remix | idle-mine-remix | https://www.crazygames.com/game/idle-mine-remix | Desktop |
| The Box of Secrets | the-box-of-secrets | https://www.crazygames.com/game/the-box-of-secrets | Desktop, Android |
| Nullify | nullify | https://www.crazygames.com/game/nullify | Desktop, Android |
| Math Push | math-push | https://www.crazygames.com/game/math-push | Desktop, Android, iOS |
| Fire Truck Driving School | fire-truck-driving-school | https://www.crazygames.com/game/fire-truck-driving-school | Desktop |
| Call of Tanks | call-of-tanks | https://www.crazygames.com/game/call-of-tanks | Desktop |
| Moto Maniac 2 | moto-maniac-2 | https://www.crazygames.com/game/moto-maniac-2 | Desktop, Android, iOS |
| Volley Random | volley-random | https://www.crazygames.com/game/volley-random | Desktop, Android, iOS |
| Noob Trolls Pro | noob-trolls-pro | https://www.crazygames.com/game/noob-trolls-pro | Desktop, Android, iOS |
| Lofi Room | lofi-room | https://www.crazygames.com/game/lofi-room | Desktop |
| IDLE Molecules | idle-molecules | https://www.crazygames.com/game/idle-molecules | Desktop, Android, iOS |
| Downtown 1930s Mafia | downtown-1930s-mafia | https://www.crazygames.com/game/downtown-1930s-mafia | Desktop |
| Idle Planet: Gym Tycoon | idle-planet-gym-tycoon | https://www.crazygames.com/game/idle-planet-gym-tycoon | Desktop, Android, iOS |
| Cyber Rage: Retribution | cyber-rage-retribution | https://www.crazygames.com/game/cyber-rage-retribution | Desktop |
| Good Doggo | good-doggo | https://www.crazygames.com/game/good-doggo | Desktop |
| Johnny n Tommy - Prank Masters | johnny-n-tommy-prank-masters | https://www.crazygames.com/game/johnny-n-tommy-prank-masters | Desktop, Android |
| Feudal Wars | feudal-wars | https://www.crazygames.com/game/feudal-wars | Desktop |
| Bakery Manager: Store Simulator | bakery-manage-store-simulator | https://www.crazygames.com/game/bakery-manage-store-simulator | Desktop, Android, iOS |
| Scary Maze | scary-maze | https://www.crazygames.com/game/scary-maze | Desktop |
| Antarctica 88 | antarctica-88 | https://www.crazygames.com/game/antarctica-88 | Desktop, Android |
| Kuzbass Horror | kuzbass-horror | https://www.crazygames.com/game/kuzbass-horror | Desktop |
| Haunted School 2 | haunted-school-2-horror-game | https://www.crazygames.com/game/haunted-school-2-horror-game | Desktop, Android |
| Cornfield | cornfield | https://www.crazygames.com/game/cornfield | Desktop, Android, iOS |
| Krampus | krampus | https://www.crazygames.com/game/krampus | Desktop, Android |
| You Are Being Watched | you-are-being-watched-horror-game | https://www.crazygames.com/game/you-are-being-watched-horror-game | Desktop |
| Evil Neighbor 2 | evil-neighbor-2 | https://www.crazygames.com/game/evil-neighbor-2 | Desktop |
| Scavenger Hunt - Hidden Items | scavenger-hunt-hidden-items | https://www.crazygames.com/game/scavenger-hunt-hidden-items | Desktop |
| 100 Doors Challenge | 100-doors-challenge | https://www.crazygames.com/game/100-doors-challenge | Desktop, Android |
| Blackriver Mystery: Hidden Objects | blackriver-mystery-hidden-objects | https://www.crazygames.com/game/blackriver-mystery-hidden-objects | Desktop, Android |
| Goalkeeper Wiz | goalkeeper-wiz | https://www.crazygames.com/game/goalkeeper-wiz | Desktop |
| Penalty Shooters 3 | penalty-shooters-3 | https://www.crazygames.com/game/penalty-shooters-3 | Desktop, Android, iOS |
| World Cup Penalty | world-cup-penalty | https://www.crazygames.com/game/world-cup-penalty | Desktop |
| Penalty Rivals | penalty-rivals | https://www.crazygames.com/game/penalty-rivals | Desktop, Android, iOS |
| Bicycle Kick Champ | bicycle-kick-champ | https://www.crazygames.com/game/bicycle-kick-champ | Desktop, Android, iOS |
| Penalty Shooters | penalty-shooters | https://www.crazygames.com/game/penalty-shooters | Desktop, Android |
| Pottery Master | pottery-master | https://www.crazygames.com/game/pottery-master | Desktop, Android, iOS |
| Nail Salon | girls-nail-salon-nail-games | https://www.crazygames.com/game/girls-nail-salon-nail-games | Desktop, Android, iOS |
| Beaver Weaver | beaver-weaver | https://www.crazygames.com/game/beaver-weaver | Desktop |
| Sandspiel | sandspiel | https://www.crazygames.com/game/sandspiel | Desktop, Android, iOS |
| Sneaker Art | sneaker-art-rvf | https://www.crazygames.com/game/sneaker-art-rvf | Desktop, Android, iOS |
| Color Match | color-match-amg | https://www.crazygames.com/game/color-match-amg | Desktop, Android, iOS |
| Home Design: Decorate House | home-design-decorate-house | https://www.crazygames.com/game/home-design-decorate-house | Desktop, Android |
| Evolution Factor | evolution-factor-1 | https://www.crazygames.com/game/evolution-factor-1 | Desktop |
| Horror Tale 3: The Witch | horror-tale-3-the-witch | https://www.crazygames.com/game/horror-tale-3-the-witch | Desktop, Android |
| Madness Project Nexus | madness-project-nexus | https://www.crazygames.com/game/madness-project-nexus | Desktop |
| Mine Blocks | mine-blocks | https://www.crazygames.com/game/mine-blocks | Desktop |
| Cat Warrior Parkour | cat-warrior-parkour | https://www.crazygames.com/game/cat-warrior-parkour | Desktop, Android, iOS |
| Mega Parkour: Obby Escape Run | mega-parkour-obby-escape-run | https://www.crazygames.com/game/mega-parkour-obby-escape-run | Desktop, Android, iOS |
| Super Onion Boy 2 | super-onion-boy-2 | https://www.crazygames.com/game/super-onion-boy-2 | Desktop, Android, iOS |
| Survive In The Forest | survive-in-the-forest | https://www.crazygames.com/game/survive-in-the-forest | Desktop |
| Glove Power | glove-power | https://www.crazygames.com/game/glove-power | Desktop |
| Stickman Destruction 3 Heroes | stickman-destruction-3-heroes | https://www.crazygames.com/game/stickman-destruction-3-heroes | Desktop |
| Professor Strange | professor-strange | https://www.crazygames.com/game/professor-strange | Desktop, Android, iOS |
| Superhero Race! | superhero-race | https://www.crazygames.com/game/superhero-race | Desktop, Android |
| Bloons Super Monkey | bloons-super-monkey | https://www.crazygames.com/game/bloons-super-monkey | Desktop |
| The Superman - Theme is Aliens | the-superman-theme-is-aliens | https://www.crazygames.com/game/the-superman-theme-is-aliens | Desktop |
| Spider Hero Street Fight | spider-hero-street-fight | https://www.crazygames.com/game/spider-hero-street-fight | Desktop |
| Web Slinging Race | web-slinging-race | https://www.crazygames.com/game/web-slinging-race | Desktop, Android, iOS |
| Bat Hero: Immortal Legend Crime Fighter | bat-hero-immortal-legend-crime-fighter | https://www.crazygames.com/game/bat-hero-immortal-legend-crime-fighter | Desktop |
| Dash Hero | dash-hero | https://www.crazygames.com/game/dash-hero | Desktop, Android, iOS |
| Bad Cat - Granny's Return | bad-cat-granny-s-return | https://www.crazygames.com/game/bad-cat-granny-s-return | Desktop, Android |
| Cat Life Simulator: Devil Cat | cat-life-simulator-devil-cat | https://www.crazygames.com/game/cat-life-simulator-devil-cat | Desktop, Android, iOS |
| StrikeForce Kitty | strikeforce-kitty | https://www.crazygames.com/game/strikeforce-kitty | Desktop |
| Kingdom Solitaire | kingdom-solitaire | https://www.crazygames.com/game/kingdom-solitaire | Desktop, Android |
| Seat Sorting Puzzle | number-race | https://www.crazygames.com/game/number-race | Desktop |
| Bus Driving Simulator | bus-driving-simulator | https://www.crazygames.com/game/bus-driving-simulator | Desktop |
| Crazy Bus | crazy-bus | https://www.crazygames.com/game/crazy-bus | Desktop, Android |
| Free Rally | free-rally | https://www.crazygames.com/game/free-rally | Desktop, Android, iOS |
| RCC City Racing | rcc-city-racing | https://www.crazygames.com/game/rcc-city-racing | Desktop |
| Demolition Derby 2 | demolition-derby-2 | https://www.crazygames.com/game/demolition-derby-2 | Desktop |
| GT Cars Mega Ramps | gt-cars-mega-ramps | https://www.crazygames.com/game/gt-cars-mega-ramps | Desktop |
| Turbo Dismounting | turbo-dismounting | https://www.crazygames.com/game/turbo-dismounting | Desktop, Android |
| Car Simulator: Crash City | car-simulator-crash-city | https://www.crazygames.com/game/car-simulator-crash-city | Desktop |
| Stickman Annihilation 2 | stickman-annihilation-2 | https://www.crazygames.com/game/stickman-annihilation-2 | Desktop |
| Ship Ramp Jumping | ship-ramp-jumping | https://www.crazygames.com/game/ship-ramp-jumping | Desktop, Android |
| Zombie Drive Survivor | zombie-drive-survivor | https://www.crazygames.com/game/zombie-drive-survivor | Desktop, Android, iOS |
| Ramp Car Jumping | ramp-car-jumping | https://www.crazygames.com/game/ramp-car-jumping | Desktop |
| Stick Crush | stick-crush | https://www.crazygames.com/game/stick-crush | Desktop, Android, iOS |
| Sportcars Crash | sportcars-crash | https://www.crazygames.com/game/sportcars-crash | Desktop, Android, iOS |
| Stickman Bullet Warriors | stickman-bullet-warriors | https://www.crazygames.com/game/stickman-bullet-warriors | Desktop, Android |
| Gunblood | gunblood | https://www.crazygames.com/game/gunblood | Desktop, Android, iOS |
| Short Life | short-life | https://www.crazygames.com/game/short-life | Desktop |
| Pixel Apocalypse: Infection Begin | pixel-apocalypse-infection-begin | https://www.crazygames.com/game/pixel-apocalypse-infection-begin | Desktop |
| Zombies Shooter: Part 2 | zombies-shooter-part-2 | https://www.crazygames.com/game/zombies-shooter-part-2 | Desktop |
| Toss the Turtle | toss-the-turtle | https://www.crazygames.com/game/toss-the-turtle | Desktop |
| Zombies Shooter | zombies-shooter-part-1 | https://www.crazygames.com/game/zombies-shooter-part-1 | Desktop |
| Pixel on Titan: AoT | pixel-on-titan-aot | https://www.crazygames.com/game/pixel-on-titan-aot | Desktop |
| Load Up and Kill | load-up-and-kill | https://www.crazygames.com/game/load-up-and-kill | Desktop, Android, iOS |
| Short Life 2 | short-life-2 | https://www.crazygames.com/game/short-life-2 | Desktop |
| The Spear Stickman | the-spear-stickman | https://www.crazygames.com/game/the-spear-stickman | Desktop, Android, iOS |
| Stick Figure Penalty 2 | stick-figure-penalty-2 | https://www.crazygames.com/game/stick-figure-penalty-2 | Desktop, Android, iOS |
| Madness Deathwish | madness-deathwish | https://www.crazygames.com/game/madness-deathwish | Desktop, Android, iOS |
| Rag Doll | rag-doll | https://www.crazygames.com/game/rag-doll | Desktop, Android, iOS |
| Strike Force Heroes 2 | strike-force-heroes-2 | https://www.crazygames.com/game/strike-force-heroes-2 | Desktop |
| Strike Force Heroes | strike-force-heroes | https://www.crazygames.com/game/strike-force-heroes | Desktop |
| Warfare 1944 | warfare-1944 | https://www.crazygames.com/game/warfare-1944 | Desktop |
| Kings Clash | kings-clash | https://www.crazygames.com/game/kings-clash | Desktop, Android |
| Tanks Battlefield: Desert | tanks-battlefield-desert | https://www.crazygames.com/game/tanks-battlefield-desert | Desktop |
| Archer Master 3D: Castle Defense | archer-master-3d-castle-defense | https://www.crazygames.com/game/archer-master-3d-castle-defense | Desktop |
| Stick Archers Battle | stick-archers-battle | https://www.crazygames.com/game/stick-archers-battle | Desktop, Android, iOS |
| Archer Defense | archer-defense | https://www.crazygames.com/game/archer-defense | Desktop, Android, iOS |
| Highway Racer | highway-racer | https://www.crazygames.com/game/highway-racer | Desktop, Android |
| Dragon Vice City | dragon-vice-city | https://www.crazygames.com/game/dragon-vice-city | Desktop |
| City Car Driving Simulator | city-car-driving-simulator | https://www.crazygames.com/game/city-car-driving-simulator | Desktop |
| Diner in the Storm | diner-in-the-storm | https://www.crazygames.com/game/diner-in-the-storm | Desktop, Android, iOS |
| Mazean | mazean-com | https://www.crazygames.com/game/mazean-com | Desktop |
| Last Play: Ragdoll Sandbox | last-play-ragdoll-sandbox-kqb | https://www.crazygames.com/game/last-play-ragdoll-sandbox-kqb | Desktop, Android |
| Silly Walkers | silly-walker | https://www.crazygames.com/game/silly-walker | Desktop, Android |
| Robot Unicorn Attack | robot-unicorn-attack | https://www.crazygames.com/game/robot-unicorn-attack | Desktop |
| Cyberpunk: Resistance | cyberpunk-resistance | https://www.crazygames.com/game/cyberpunk-resistance | Desktop |
| No Pain No Gain - Ragdoll Sandbox | no-pain-no-gain-ragdoll-sandbox | https://www.crazygames.com/game/no-pain-no-gain-ragdoll-sandbox | Desktop, Android, iOS |
| Planet Evolution: Idle Clicker | planet-evolution-idle-clicker | https://www.crazygames.com/game/planet-evolution-idle-clicker | Desktop |
| Netquel | netquel-com | https://www.crazygames.com/game/netquel-com | Desktop, Android, iOS |
| Space Company | space-company | https://www.crazygames.com/game/space-company | Desktop |
| First Colony | first-colony | https://www.crazygames.com/game/first-colony | Desktop, Android, iOS |
| Galaxy Control: 3D Strategy | galaxy-control-3d-strategy | https://www.crazygames.com/game/galaxy-control-3d-strategy | Desktop, Android, iOS |
| Obby: +1 to Spaceflight Altitude | obby-1-to-spaceflight-altitude | https://www.crazygames.com/game/obby-1-to-spaceflight-altitude | Desktop, Android, iOS |
| Space Museum Escape | space-museum-escape | https://www.crazygames.com/game/space-museum-escape | Desktop, Android |
| Build your Rocket | build-your-rocket | https://www.crazygames.com/game/build-your-rocket | Desktop, Android |
| Space Flight | space-flight | https://www.crazygames.com/game/space-flight | Desktop, Android |
| Space City - Build Your Empire | space-city-build-your-empire | https://www.crazygames.com/game/space-city-build-your-empire | Desktop |
| Same Game Fruit Collapse | same-game-collapse | https://www.crazygames.com/game/same-game-collapse | Desktop, Android, iOS |
| SpiderDoll | spiderdoll | https://www.crazygames.com/game/spiderdoll | Desktop, Android |
| Plumber Pipe Out | plumber | https://www.crazygames.com/game/plumber | Desktop |
| Cube Stories: Escape | cube-stories-escape | https://www.crazygames.com/game/cube-stories-escape | Desktop, Android |
| Pouring Puzzle | pouring-puzzle | https://www.crazygames.com/game/pouring-puzzle | Desktop, Android, iOS |
| Noob Snake 2048 | noob-snake-2048 | https://www.crazygames.com/game/noob-snake-2048 | Desktop, Android, iOS |
| Inca Cubes 2048 | inca-cubes-2048 | https://www.crazygames.com/game/inca-cubes-2048 | Desktop, Android, iOS |
| Merge Block 2048 | merge-block-2048 | https://www.crazygames.com/game/merge-block-2048 | Desktop, Android |
| Merge Blocks 3D | merge-blocks-3d | https://www.crazygames.com/game/merge-blocks-3d | Desktop, Android |
| Crazy 2048 Balls | 2048-balls | https://www.crazygames.com/game/2048-balls | Desktop, Android, iOS |
| Get 1000 | get-1000 | https://www.crazygames.com/game/get-1000 | Desktop |
| Number Shoot | number-shoot | https://www.crazygames.com/game/number-shoot | Desktop, Android |
| Clone2048 | clone2048 | https://www.crazygames.com/game/clone2048 | Desktop |
| 3D Flight Simulator | 3d-flight-simulator | https://www.crazygames.com/game/3d-flight-simulator | Desktop |
| War Brokers | war-brokers-io | https://www.crazygames.com/game/war-brokers-io | Desktop, Android |
| Free Rally: Vice | free-rally-vice | https://www.crazygames.com/game/free-rally-vice | Desktop |
| Copter.io | copter-io | https://www.crazygames.com/game/copter-io | Desktop, Android, iOS |
| Crazy Combat | crazy-combat | https://www.crazygames.com/game/crazy-combat | Desktop |
| Seek and Destroy | seek-and-destroy | https://www.crazygames.com/game/seek-and-destroy | Desktop |
| Free Rally: Lost Angeles | free-rally-lost-angeles | https://www.crazygames.com/game/free-rally-lost-angeles | Desktop |
| Free Rally 2 | free-rally-2 | https://www.crazygames.com/game/free-rally-2 | Desktop |
| Plane Crash Ragdoll Simulator | plane-crash-ragdoll-simulator | https://www.crazygames.com/game/plane-crash-ragdoll-simulator | Desktop, Android, iOS |
| Free Rally: Pripyat | fr-pripyat | https://www.crazygames.com/game/fr-pripyat | Desktop, Android, iOS |
| Switch Wheel: Race Master | switch-wheel-race-master | https://www.crazygames.com/game/switch-wheel-race-master | Desktop, Android |
| Epic Sword Battle! Fight in Arena | epic-sword-battle-fight-in-arena | https://www.crazygames.com/game/epic-sword-battle-fight-in-arena | Desktop, Android, iOS |
| Falling Art Ragdoll Simulator | falling-art-ragdoll-simulator | https://www.crazygames.com/game/falling-art-ragdoll-simulator | Desktop, Android |
| Craft 4eva | craft-4eva | https://www.crazygames.com/game/craft-4eva | Desktop, Android |
| I Don't Even Know | i-dont-even-know | https://www.crazygames.com/game/i-dont-even-know | Desktop |
| Doodieman Voodoo | doodieman-voodoo | https://www.crazygames.com/game/doodieman-voodoo | Desktop, Android, iOS |
| World's Hardest Game 2 | worlds-hardest-game-2 | https://www.crazygames.com/game/worlds-hardest-game-2 | Desktop |
| The Unfair Platformer | the-unfair-platformer | https://www.crazygames.com/game/the-unfair-platformer | Desktop |
| Witchy Sacrifices | witchy-sacrifices | https://www.crazygames.com/game/witchy-sacrifices | Desktop |
| Mk48.io | mk48-io | https://www.crazygames.com/game/mk48-io | Desktop, Android, iOS |
| Jet Boat Racing | jet-boat-racing | https://www.crazygames.com/game/jet-boat-racing | Desktop |
| DuckPark.io | duckpark-io | https://www.crazygames.com/game/duckpark-io | Desktop, Android, iOS |
| War Sea | war-sea | https://www.crazygames.com/game/war-sea | Desktop, Android, iOS |
| Stabfish 2 | stabfish2-io-multiplayer | https://www.crazygames.com/game/stabfish2-io-multiplayer | Desktop, Android, iOS |
| Big Shark | big-shark | https://www.crazygames.com/game/big-shark | Desktop, Android |
| CyberShark | cybershark | https://www.crazygames.com/game/cybershark | Desktop, Android |
| Monster Box | monster-box-bae | https://www.crazygames.com/game/monster-box-bae | Desktop, Android |
| Unicorn Family Simulator Magic World | unicorn-family-simulator-magic-world | https://www.crazygames.com/game/unicorn-family-simulator-magic-world | Desktop |
| Day D Tower Rush | day-d-tower-rush | https://www.crazygames.com/game/day-d-tower-rush | Desktop, Android |
| Sharkosaurus Rampage | sharkosaurus-rampage | https://www.crazygames.com/game/sharkosaurus-rampage | Desktop |
| Dino Crowd | dino-crowd | https://www.crazygames.com/game/dino-crowd | Desktop, Android |
| Dino Domination | dino-domination | https://www.crazygames.com/game/dino-domination | Desktop, Android |
| Dinosaurs Merge Master | dinosaurs-merge-master | https://www.crazygames.com/game/dinosaurs-merge-master | Desktop, Android, iOS |
| Cell to Singularity: Mesozoic Valley | cell-to-singularity-mesozoic-valley | https://www.crazygames.com/game/cell-to-singularity-mesozoic-valley | Desktop, Android |
| Dino Defense | dino-defense | https://www.crazygames.com/game/dino-defense | Desktop, Android, iOS |
| Idle Airline Tycoon | idle-airline-tycoon | https://www.crazygames.com/game/idle-airline-tycoon | Desktop, Android, iOS |
| Idle Cinema Tycoon | idle-cinema-tycoon | https://www.crazygames.com/game/idle-cinema-tycoon | Desktop, Android, iOS |
| Dig Tycoon | dig-tycoon-idle-game-3d | https://www.crazygames.com/game/dig-tycoon-idle-game-3d | Desktop, Android, iOS |
| Oil Mining 3D: Petrol Factory | oil-mining-3d-petrol-factory | https://www.crazygames.com/game/oil-mining-3d-petrol-factory | Desktop |
| Advent Mahjong | advent-mahjong | https://www.crazygames.com/game/advent-mahjong | Desktop, Android, iOS |
| Snow Farm Happy New Year | snow-farm-happy-new-year | https://www.crazygames.com/game/snow-farm-happy-new-year | Desktop, Android, iOS |
| Monster Christmas Terror | monster-christmas-terror | https://www.crazygames.com/game/monster-christmas-terror | Desktop |
| Ellie Christmas Makeup | ellie-christmas-makeup | https://www.crazygames.com/game/ellie-christmas-makeup | Desktop, Android, iOS |
| Hot Lava Floor | hot-lava-floor | https://www.crazygames.com/game/hot-lava-floor | Desktop |
| Noob: Zombie Prison Escape | noob-zombie-prison-escape | https://www.crazygames.com/game/noob-zombie-prison-escape | Desktop, Android |
| Ninja Parkour Multiplayer | ninja-parkour-multiplayer | https://www.crazygames.com/game/ninja-parkour-multiplayer | Desktop, Android, iOS |
| Lurkers.io | lurkers-io | https://www.crazygames.com/game/lurkers-io | Desktop, Android, iOS |
| Skyland Survive With Noob! | skyblock-survive-with-noob | https://www.crazygames.com/game/skyblock-survive-with-noob | Desktop, Android, iOS |
| Noob Miner: Escape From Prison | noob-miner-escape-from-prison | https://www.crazygames.com/game/noob-miner-escape-from-prison | Desktop, Android |
| Pet Trainer Duel | pet-trainer-duel | https://www.crazygames.com/game/pet-trainer-duel | Desktop |
| Pet Healer - Vet Hospital | pet-healer-vet-hospital | https://www.crazygames.com/game/pet-healer-vet-hospital | Desktop, Android |
| Castaway | castaway | https://www.crazygames.com/game/castaway | Desktop |
| Biomons Island 3D | biomons-island-3d | https://www.crazygames.com/game/biomons-island-3d | Desktop, Android |
| Monster Mash: Pet Trainer | monster-mash-pet-trainer | https://www.crazygames.com/game/monster-mash-pet-trainer | Desktop, Android |
| Yokai Party | yokai-party | https://www.crazygames.com/game/yokai-party | Desktop, Android, iOS |
| Ships 3D | ships-3d | https://www.crazygames.com/game/ships-3d | Desktop, Android, iOS |
| Cannon Balls 3D | cannon-balls-3d | https://www.crazygames.com/game/cannon-balls-3d | Desktop, Android, iOS |
