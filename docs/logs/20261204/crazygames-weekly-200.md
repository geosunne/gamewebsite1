# BTW game：2026-12-04 CrazyGames 每周新增200款

## 本次增量
基线origin/main `22ce16a6592f6940062da1d16930f62e32400f2b`，目录2183款。全新批次首轮56款，只续跑本批补齐144款，净新增200款，总数2383；CrazyGames1065、Minigame844、其他474，33分类。没有移除或覆盖旧游戏身份、iframe或图片。

## 候选发现与淘汰
首轮执行`python3 import_crazygames_embed_games.py --limit 200 --discover-categories`，扫描185个真实分类/标签后得到56款。读取提供方robots.txt中声明的sitemap-index，再跟随其实际列出的英文sitemap，发现685个已发布分类/标签及分页、4884个真实游戏来源页。部分分页HTML为客户端加载空列表，因此使用同一官方sitemap明确公布的游戏地址补充候选，不猜测私有API、不绕过提供方限制。

导入器新增上述后备发现及分页支持，保留Playhop过滤、明确allowEmbed布尔true、来源ID/标题/slug/iframe四类去重和响应链检查。早期续跑仅重扫分类，发现客户端分页空列表后中断；尚未保存新条目，仍从本批56款安全续跑。最终累计检查943候选，接受200、淘汰743：未开放嵌入683、身份重复35、缺来源数据20、缺完整操作说明5。无扫描错误。

## 来源证据与构建
200款均保留真实来源ID/URL、本次核对时间、完整来源操作说明、来源设备标注与响应链证据；设备Desktop200、Android74、iOS51，设备信息为来源标注，并非实机测试。全部200个iframe返回HTTP200/text/html/HTTPS，无重定向；X-Frame-Options和CSP frame-ancestors检查通过。

依次运行generate_static_pages.py --data-file static_html/all_games.json、optimize_seo.py、update_sitemap.py。新增200张320×200本地WebP，源图/发布图一致。生成2383个详情页、首页/目录/33分类、FAQ与VideoGame结构化数据；保留19款退役边缘路由、6款sitemap排除。XML/TXT均2423条（2377个游戏地址）。

## 发布前验证
- Python语法及git diff --check通过。
- 导入器11项专项测试通过；完整构建后51项回归通过，包含test_seo_repairs、test_crazygames_geo、test_retired_routes、test_catalog_freshness、test_home_grid、test_brand_assets。
- 净增200、旧目录保留及四类去重、2383详情页与目录一一对应、2429 HTML、155815内部引用、全部canonical、新增完整来源操作/FAQ/JSON-LD、200张320×200 WebP通过。
- sitemap.xml/sitemap.txt顺序、集合及目录/排除清单完全一致。
- ego-browser检查本地首页、目录、Puzzle分类及Flappy Dunk、The Evolution of Trust、Vector TD新增页；入口可见图片无加载失败。Flappy Dunk初现提供方Connection issues，使用提供方Continue offline后进入真实教程画面；The Evolution of Trust显示实际启动界面。地址与页面验证不代表逐款完整试玩；没有逐款完整试玩。

## 发布与回滚
全部发布前检查通过后按SOP合并spike/fullstack及main、正常推送origin/main，由既有Cloudflare Pages Git集成发布。随后核对对应main SHA的Cloudflare completed/success回执，再对正式域名目录、全部200新页/图片、sitemap和canonical执行线上核验。最终提交SHA、部署回执、逐项线上检查结果和播放器后续观察另存运行证据，不以push代替部署。

必要时revert本次main合并提交并经Pages重新发布。第三方许可、网络及内容可能变化。

运行证据：/Users/bjit208/.codex/automations/btw-game-200/runs/20261204T010000Z/。

## 新增游戏清单
| 游戏 | slug | 来源 | 来源设备标注 |
| --- | --- | --- | --- |
| Vector TD | vector-td | https://www.crazygames.com/game/vector-td | Desktop |
| Flappy Dunk | flappy-dunk | https://www.crazygames.com/game/flappy-dunk | Desktop, Android, iOS |
| Bike Trial Xtreme Forest | bike-trial-xtreme-forest | https://www.crazygames.com/game/bike-trial-xtreme-forest | Desktop |
| Solitaire: The Great Journey | solitaire-the-great-journey | https://www.crazygames.com/game/solitaire-the-great-journey | Desktop, Android |
| Gravity Arena Shooter | gravity-arena-shooter | https://www.crazygames.com/game/gravity-arena-shooter | Desktop, Android |
| Block Puzzle Plus | block-puzzle-plus | https://www.crazygames.com/game/block-puzzle-plus | Desktop |
| Gravity Crowd | gravity-crowd | https://www.crazygames.com/game/gravity-crowd | Desktop, Android |
| American Truck Driver | american-truck-driver | https://www.crazygames.com/game/american-truck-driver | Desktop, Android |
| Stickman That One Level | stickman-that-one-level | https://www.crazygames.com/game/stickman-that-one-level | Desktop, Android, iOS |
| Escape the Dog | escape-the-dog | https://www.crazygames.com/game/escape-the-dog | Desktop |
| Idle Dice | idle-dice | https://www.crazygames.com/game/idle-dice | Desktop, Android, iOS |
| Make Up Queen R | make-up-queen-r | https://www.crazygames.com/game/make-up-queen-r | Desktop, Android, iOS |
| Hand Over Hand | hand-over-hand | https://www.crazygames.com/game/hand-over-hand | Desktop, Android |
| Car Crash Simulator Royale | car-crash-simulator-royale | https://www.crazygames.com/game/car-crash-simulator-royale | Desktop |
| BrutalMania.io (Brutal Mania) | brutalmania-io | https://www.crazygames.com/game/brutalmania-io | Desktop, Android, iOS |
| Lethal Sniper 3D: Army Soldier | lethal-sniper-3d-army-soldier | https://www.crazygames.com/game/lethal-sniper-3d-army-soldier | Desktop |
| Burnin' Rubber Crash n' Burn | burnin-rubber-crash-n-burn | https://www.crazygames.com/game/burnin-rubber-crash-n-burn | Desktop |
| Battle for the Galaxy | battle-for-the-galaxy | https://www.crazygames.com/game/battle-for-the-galaxy | Desktop |
| Qube 2048 | qube-2048-elf | https://www.crazygames.com/game/qube-2048-elf | Desktop, Android |
| Aquapark Balls Party | aquapark-balls-party | https://www.crazygames.com/game/aquapark-balls-party | Desktop |
| Castle Wars: Middle Ages | castle-wars-middle-ages | https://www.crazygames.com/game/castle-wars-middle-ages | Desktop |
| Ball Blast | ball-blast | https://www.crazygames.com/game/ball-blast | Desktop, Android, iOS |
| Total Crush | total-crush | https://www.crazygames.com/game/total-crush | Desktop |
| Captains Idle | captains-idle | https://www.crazygames.com/game/captains-idle | Desktop |
| Hotel Rush: Merge Story | merge-hotel-dev | https://www.crazygames.com/game/merge-hotel-dev | Desktop, Android, iOS |
| Farm Family | farm-family | https://www.crazygames.com/game/farm-family | Desktop, Android |
| Supply Chain Idle | supply-chain-idle | https://www.crazygames.com/game/supply-chain-idle | Desktop |
| Fill The Fridge | fill-the-fridge | https://www.crazygames.com/game/fill-the-fridge | Desktop, Android |
| Merge Fruits | merge-fruits | https://www.crazygames.com/game/merge-fruits | Desktop, Android, iOS |
| Dalgona Candy Honeycomb Cookie | dalgona-candy-honeycomb-cookie-kam | https://www.crazygames.com/game/dalgona-candy-honeycomb-cookie-kam | Desktop, Android, iOS |
| Papa Louie: When Pizzas Attack | papa-louie | https://www.crazygames.com/game/papa-louie | Desktop |
| Tri-Achnid | tri-achnid | https://www.crazygames.com/game/tri-achnid | Desktop |
| Back 2 School Makeover | back-2-school-makeover | https://www.crazygames.com/game/back-2-school-makeover | Desktop, Android, iOS |
| Braided Hairstyles Fashion | tiktok-braided-hairstyles | https://www.crazygames.com/game/tiktok-braided-hairstyles | Desktop, Android, iOS |
| Fashion Dress Up Challenge | fashion-dress-up-challenge | https://www.crazygames.com/game/fashion-dress-up-challenge | Desktop, Android |
| Anime Princess Dress Up | anime-princess-dress-up-games | https://www.crazygames.com/game/anime-princess-dress-up-games | Desktop, Android |
| College Sport Team Makeover | college-sport-team-makeover | https://www.crazygames.com/game/college-sport-team-makeover | Desktop, Android |
| Anime Kawaii Dress Up | anime-kawaii-dress-up-games | https://www.crazygames.com/game/anime-kawaii-dress-up-games | Desktop, Android |
| Girl Coloring Dress Up | girl-coloring-dress-up-games | https://www.crazygames.com/game/girl-coloring-dress-up-games | Desktop, Android |
| Cyberpunk City Hairstyles | cyberpunk-city-hairstyles | https://www.crazygames.com/game/cyberpunk-city-hairstyles | Desktop, Android, iOS |
| Idle Soccer Manager | idle-football-manager | https://www.crazygames.com/game/idle-football-manager | Desktop |
| Battalion Commander 2 | battalion-commander-2 | https://www.crazygames.com/game/battalion-commander-2 | Desktop, Android, iOS |
| Guns of Rage | guns-of-rage | https://www.crazygames.com/game/guns-of-rage | Desktop, Android |
| Anime Girls Dress Up Games | anime-girls-dress-up-games | https://www.crazygames.com/game/anime-girls-dress-up-games | Desktop, Android |
| Furry Dress Up: Anime Creator | furry-dress-up-anime-creator | https://www.crazygames.com/game/furry-dress-up-anime-creator | Desktop, Android |
| Anime Boy | anime-boy-dress-up-games | https://www.crazygames.com/game/anime-boy-dress-up-games | Desktop, Android |
| Sky Car Drift | sky-car-drift | https://www.crazygames.com/game/sky-car-drift | Desktop, Android |
| Fantasy Avatar Anime Dress Up | fantasy-avatar-anime-dress-up | https://www.crazygames.com/game/fantasy-avatar-anime-dress-up | Desktop, Android |
| Anime Couple Dress Up | anime-couple-dress-up | https://www.crazygames.com/game/anime-couple-dress-up | Desktop, Android |
| Love Calculator | true-love-calculator-nzw | https://www.crazygames.com/game/true-love-calculator-nzw | Desktop, Android, iOS |
| HypeMaster | hypemaster | https://www.crazygames.com/game/hypemaster | Desktop, Android |
| Office Kissing (Japanese) | office-kissing | https://www.crazygames.com/game/office-kissing | Desktop |
| Harley Learns To Love | harley-learns-to-love | https://www.crazygames.com/game/harley-learns-to-love | Desktop, Android, iOS |
| Oh So Lucky, Doctor! | oh-so-lucky-doctor | https://www.crazygames.com/game/oh-so-lucky-doctor | Desktop |
| Love In Style | love-in-style | https://www.crazygames.com/game/love-in-style | Desktop, Android, iOS |
| Emerald and Amber | emerald-and-amber | https://www.crazygames.com/game/emerald-and-amber | Desktop, Android, iOS |
| Cubefield | cubefield | https://www.crazygames.com/game/cubefield | Desktop |
| Decorate My BMW M5 | pimp-my-bmw-m5 | https://www.crazygames.com/game/pimp-my-bmw-m5 | Desktop, Android, iOS |
| Dolphin Olympics | dolphin-olympics | https://www.crazygames.com/game/dolphin-olympics | Desktop |
| Warfare 1917 | warfare-1917 | https://www.crazygames.com/game/warfare-1917 | Desktop |
| This Is The Only Level | this-is-the-only-level | https://www.crazygames.com/game/this-is-the-only-level | Desktop |
| Cursed Treasure | cursed-treasure | https://www.crazygames.com/game/cursed-treasure | Desktop, Android, iOS |
| Dice Wars | dice-wars | https://www.crazygames.com/game/dice-wars | Desktop, Android, iOS |
| Duck Life 2 | ducklife-2 | https://www.crazygames.com/game/ducklife-2 | Desktop |
| Duck Life 3 | ducklife-3 | https://www.crazygames.com/game/ducklife-3 | Desktop |
| Rally Point 2 | rally-point-2 | https://www.crazygames.com/game/rally-point-2 | Desktop |
| Cursed Treasure Level Pack | cursed-treasure-level-pack | https://www.crazygames.com/game/cursed-treasure-level-pack | Desktop, Android, iOS |
| Chibi Knight | chibi-knight | https://www.crazygames.com/game/chibi-knight | Desktop |
| Knightmare Tower | knightmare-tower | https://www.crazygames.com/game/knightmare-tower | Desktop |
| Takeover | takeover | https://www.crazygames.com/game/takeover | Desktop, Android, iOS |
| Sushi Go Round | sushi-go-round | https://www.crazygames.com/game/sushi-go-round | Desktop |
| Bloons Tower Defense 4 Expansion | bloons-tower-defense-4-expansion | https://www.crazygames.com/game/bloons-tower-defense-4-expansion | Desktop, Android, iOS |
| Grow Valley | grow-valley | https://www.crazygames.com/game/grow-valley | Desktop, Android, iOS |
| Earth Taken | earth-taken | https://www.crazygames.com/game/earth-taken | Desktop |
| Desktop Tower Defense | desktop-tower-defense | https://www.crazygames.com/game/desktop-tower-defense | Desktop, Android, iOS |
| Zombo Buster Rising Remastered | zombo-buster-rising | https://www.crazygames.com/game/zombo-buster-rising | Desktop |
| Rogue Soul 2 | rogue-soul-2 | https://www.crazygames.com/game/rogue-soul-2 | Desktop |
| Grow Island | grow-island | https://www.crazygames.com/game/grow-island | Desktop |
| Time to Park | time-to-park | https://www.crazygames.com/game/time-to-park | Desktop, Android, iOS |
| Particle Clicker | particle-clicker | https://www.crazygames.com/game/particle-clicker | Desktop, Android, iOS |
| Kuja | kuja | https://www.crazygames.com/game/kuja | Desktop |
| The Impossible Game | the-impossible-game | https://www.crazygames.com/game/the-impossible-game | Desktop |
| Rally Point 4 | rally-point-4 | https://www.crazygames.com/game/rally-point-4 | Desktop |
| Keeper of the Grove 2 | keeper-of-the-grove-2 | https://www.crazygames.com/game/keeper-of-the-grove-2 | Desktop |
| Injustice Gods Among Us | injustice-gods-among-us | https://www.crazygames.com/game/injustice-gods-among-us | Desktop |
| Bloons | bloons | https://www.crazygames.com/game/bloons | Desktop |
| Crazy Flasher 3 | crazy-flasher-3 | https://www.crazygames.com/game/crazy-flasher-3 | Desktop |
| Frontline Defense | frontline-defense | https://www.crazygames.com/game/frontline-defense | Desktop, Android, iOS |
| Donut vs Donut | donut-vs-donut | https://www.crazygames.com/game/donut-vs-donut | Desktop |
| Hammer 2 | hammer-2 | https://www.crazygames.com/game/hammer-2 | Desktop |
| Extreme Pamplona | extreme-pamplona | https://www.crazygames.com/game/extreme-pamplona | Desktop |
| Speed Racing Pro 2 | speed-racing-pro-2 | https://www.crazygames.com/game/speed-racing-pro-2 | Desktop |
| Sports Hero | sports-hero | https://www.crazygames.com/game/sports-hero | Desktop |
| Stickman Skate: 360 Epic City | stickman-skate-360-epic-city | https://www.crazygames.com/game/stickman-skate-360-epic-city | Desktop, Android, iOS |
| Slendrina Must Die: The Cellar | slenderina-must-die | https://www.crazygames.com/game/slenderina-must-die | Desktop |
| Classic Bowling | classic-bowling | https://www.crazygames.com/game/classic-bowling | Desktop, Android, iOS |
| 3D Car Simulator | 3d-car-simulator | https://www.crazygames.com/game/3d-car-simulator | Desktop |
| Pinturillo 2 | pinturillo | https://www.crazygames.com/game/pinturillo | Desktop |
| Big Tower Tiny Square | big-tower-tiny-square | https://www.crazygames.com/game/big-tower-tiny-square | Desktop |
| Blocky Trials | blocky-trials | https://www.crazygames.com/game/blocky-trials | Desktop |
| Cinema Panic 2 | cinema-panic-2 | https://www.crazygames.com/game/cinema-panic-2 | Desktop |
| Badland | badland | https://www.crazygames.com/game/badland | Desktop, Android, iOS |
| Clash of Vikings | clash-of-vikings | https://www.crazygames.com/game/clash-of-vikings | Desktop, Android, iOS |
| Tube Jumpers | tube-jumpers | https://www.crazygames.com/game/tube-jumpers | Desktop |
| Balloons.io | balloonsio | https://www.crazygames.com/game/balloonsio | Desktop |
| TableTop Idle (Remastered) | tabletop-idle | https://www.crazygames.com/game/tabletop-idle | Desktop |
| Drunk-Fu: Wasted Masters | drunk-fu-wasted-masters | https://www.crazygames.com/game/drunk-fu-wasted-masters | Desktop |
| ZombieCraft.io | zombiecraftio | https://www.crazygames.com/game/zombiecraftio | Desktop |
| Toy Car Simulator | toy-car-simulator | https://www.crazygames.com/game/toy-car-simulator | Desktop |
| Drift Runner 3D | drift-runner-3d | https://www.crazygames.com/game/drift-runner-3d | Desktop |
| Bomber Friends | bomber-friends | https://www.crazygames.com/game/bomber-friends | Desktop, Android, iOS |
| Offroad Dirt Racing 3D | offroad-dirt-racing-3d | https://www.crazygames.com/game/offroad-dirt-racing-3d | Desktop |
| Burnout Drift 2: Hilltop | burnout-drift-hilltop | https://www.crazygames.com/game/burnout-drift-hilltop | Desktop |
| Penalty Superstar | penalty-superstar | https://www.crazygames.com/game/penalty-superstar | Desktop |
| Duck Life: Space | duck-life-space | https://www.crazygames.com/game/duck-life-space | Desktop |
| Heroic Battle | heroic-battle | https://www.crazygames.com/game/heroic-battle | Desktop |
| Advanced Pixel Apocalypse 3 | advanced-pixel-apocalypse-3 | https://www.crazygames.com/game/advanced-pixel-apocalypse-3 | Desktop |
| Ping Pong Chaos | ping-pong-chaos | https://www.crazygames.com/game/ping-pong-chaos | Desktop, Android |
| Wild Animal Zoo City Simulator | wild-animal-zoo-city-simulator | https://www.crazygames.com/game/wild-animal-zoo-city-simulator | Desktop |
| Pixel Wars of Hero | pixel-wars-of-hero | https://www.crazygames.com/game/pixel-wars-of-hero | Desktop |
| Idle Ants | idle-ants | https://www.crazygames.com/game/idle-ants | Desktop, Android, iOS |
| Basket Monsterz | basket-monsterz | https://www.crazygames.com/game/basket-monsterz | Desktop, Android, iOS |
| Grow RPG | grow-rpg | https://www.crazygames.com/game/grow-rpg | Desktop, Android, iOS |
| Eagle Ride | eagle-ride | https://www.crazygames.com/game/eagle-ride | Desktop, Android |
| Cow Defender | cow-defender | https://www.crazygames.com/game/cow-defender | Desktop |
| Stickman Army: The Resistance | stickman-army-the-resistance | https://www.crazygames.com/game/stickman-army-the-resistance | Desktop, Android, iOS |
| Hex Color Idle | hex-color-idle | https://www.crazygames.com/game/hex-color-idle | Desktop, Android, iOS |
| Crazy Pig Simulator | crazy-pig-simulator | https://www.crazygames.com/game/crazy-pig-simulator | Desktop |
| Tank Battle: War Commander | tank-battle-war-commander | https://www.crazygames.com/game/tank-battle-war-commander | Desktop, Android, iOS |
| Slightly Annoying Traffic | slightly-annoying-traffic | https://www.crazygames.com/game/slightly-annoying-traffic | Desktop |
| Royal City Clashers 3 | royal-city-clashers-3 | https://www.crazygames.com/game/royal-city-clashers-3 | Desktop |
| Zombie Survival Ultimate | zombie-survival-ultimate | https://www.crazygames.com/game/zombie-survival-ultimate | Desktop |
| Moto Rider 3D | moto-rider-3d | https://www.crazygames.com/game/moto-rider-3d | Desktop |
| Miners' Adventure | miners-adventure | https://www.crazygames.com/game/miners-adventure | Desktop |
| City Car Driving Simulator 2 | city-car-driving-simulator-2 | https://www.crazygames.com/game/city-car-driving-simulator-2 | Desktop |
| City Car Driving Simulator 3 | city-car-driving-simulator-3 | https://www.crazygames.com/game/city-car-driving-simulator-3 | Desktop |
| Jeff's Revenge | jeffs-revenge | https://www.crazygames.com/game/jeffs-revenge | Desktop |
| Offroader V6 | offroader-v6 | https://www.crazygames.com/game/offroader-v6 | Desktop |
| The Binding of Isaac DEMO | the-binding-of-isaac-demo | https://www.crazygames.com/game/the-binding-of-isaac-demo | Desktop |
| FL Tron | fl-tron | https://www.crazygames.com/game/fl-tron | Desktop |
| Shoot Your Nightmare: Space Isolation | shoot-your-nightmare-space-isolation | https://www.crazygames.com/game/shoot-your-nightmare-space-isolation | Desktop |
| City Car Racer | city-car-racer | https://www.crazygames.com/game/city-car-racer | Desktop |
| Crazy Stunt Cars | crazy-stunt-cars | https://www.crazygames.com/game/crazy-stunt-cars | Desktop |
| Gangster Vegas Grand City | gangstar-vegas-grand-city | https://www.crazygames.com/game/gangstar-vegas-grand-city | Desktop |
| Secret Agent James | gangster-contract-mafia-wars | https://www.crazygames.com/game/gangster-contract-mafia-wars | Desktop |
| Grow Cube | grow-cube | https://www.crazygames.com/game/grow-cube | Desktop, Android, iOS |
| Heart Box | heart-box | https://www.crazygames.com/game/heart-box | Desktop, Android, iOS |
| Plated Glory | plated-glory | https://www.crazygames.com/game/plated-glory | Desktop |
| Maze Planet 3D | maze-planet-3d | https://www.crazygames.com/game/maze-planet-3d | Desktop |
| Block Pixel Gun Apocalypse 3 | block-pixel-gun-apocalypse-3 | https://www.crazygames.com/game/block-pixel-gun-apocalypse-3 | Desktop |
| Mad Boss | mad-boss | https://www.crazygames.com/game/mad-boss | Desktop |
| CrazySteve.io | crazysteveio | https://www.crazygames.com/game/crazysteveio | Desktop |
| Clashed Metal Drifting Wars | clashed-metal-drifting-wars | https://www.crazygames.com/game/clashed-metal-drifting-wars | Desktop |
| Drop Kick: World Cup | drop-kick-world-cup-2018 | https://www.crazygames.com/game/drop-kick-world-cup-2018 | Desktop, Android, iOS |
| Samurai Showdown | samurai-showdown | https://www.crazygames.com/game/samurai-showdown | Desktop |
| Sudden Attack | sudden-attack | https://www.crazygames.com/game/sudden-attack | Desktop |
| Galactic Grind | galactic-grind | https://www.crazygames.com/game/galactic-grind | Desktop, Android, iOS |
| Grow Tower | grow-tower | https://www.crazygames.com/game/grow-tower | Desktop |
| Crazy Stunt Cars 2 | crazy-stunt-cars-2 | https://www.crazygames.com/game/crazy-stunt-cars-2 | Desktop |
| Super Racing GT: Drag Pro | super-racing-gt-drag-pro | https://www.crazygames.com/game/super-racing-gt-drag-pro | Desktop, Android, iOS |
| Burnout Drift 3: Seaport Max | burnout-drift-seaport-max | https://www.crazygames.com/game/burnout-drift-seaport-max | Desktop |
| Stunt Mania 3D | stunt-mania-3d | https://www.crazygames.com/game/stunt-mania-3d | Desktop |
| Stickman Army: Team Battle | stickman-army-team-battle | https://www.crazygames.com/game/stickman-army-team-battle | Desktop, Android, iOS |
| red | red | https://www.crazygames.com/game/red | Desktop |
| Offroad Prado Mountain Hill Climbing | offroad-prado-mountain-hill-climbing | https://www.crazygames.com/game/offroad-prado-mountain-hill-climbing | Desktop |
| Rio Rex | rio-rex | https://www.crazygames.com/game/rio-rex | Desktop |
| 10 More Bullets | 10-more-bullets-html5 | https://www.crazygames.com/game/10-more-bullets-html5 | Desktop, Android, iOS |
| Space Battle | space-battle | https://www.crazygames.com/game/space-battle | Desktop |
| Car Tuning Simulator | car-tuning-simulator | https://www.crazygames.com/game/car-tuning-simulator | Desktop |
| 10 Bullets - HTML 5 | 10-bullets-html-5 | https://www.crazygames.com/game/10-bullets-html-5 | Desktop, Android, iOS |
| Flow Mania | flow-mania | https://www.crazygames.com/game/flow-mania | Desktop, Android, iOS |
| Idle Chopper | idle-chopper | https://www.crazygames.com/game/idle-chopper | Desktop |
| Soccer Challenge | finger-soccer-world-cup-multiplayer | https://www.crazygames.com/game/finger-soccer-world-cup-multiplayer | Desktop |
| Fish Eat Fishes | fish-eat-fishes | https://www.crazygames.com/game/fish-eat-fishes | Desktop |
| Pinball Arcade | pinball | https://www.crazygames.com/game/pinball | Desktop |
| RCC Stunt Cars | rcc-stunt-cars | https://www.crazygames.com/game/rcc-stunt-cars | Desktop |
| Kakato Otoshi | kakato-otoshi | https://www.crazygames.com/game/kakato-otoshi | Desktop |
| Rotate | rotate | https://www.crazygames.com/game/rotate | Desktop |
| Jeff the Killer: Horrendous Smile | jeff-the-killer-horrendous-smile | https://www.crazygames.com/game/jeff-the-killer-horrendous-smile | Desktop |
| Crazy Moto Stunts | crazy-moto-stunts | https://www.crazygames.com/game/crazy-moto-stunts | Desktop |
| Foot Chinko: Russia 2018 | foot-chinko-russia-2018 | https://www.crazygames.com/game/foot-chinko-russia-2018 | Desktop, Android, iOS |
| Slenderman VS Freddy The Fazbear | slenderman-vs-freddy-the-fazbear | https://www.crazygames.com/game/slenderman-vs-freddy-the-fazbear | Desktop |
| Crazy Stunt Cars Multiplayer | crazy-stunt-cars-multiplayer | https://www.crazygames.com/game/crazy-stunt-cars-multiplayer | Desktop |
| Sure Shot | sure-shot | https://www.crazygames.com/game/sure-shot | Desktop |
| While We Sleep: Slendrina Is Here | while-we-sleep-slendrina-is-here | https://www.crazygames.com/game/while-we-sleep-slendrina-is-here | Desktop |
| Bouncy Dunk | bouncy-dunk | https://www.crazygames.com/game/bouncy-dunk | Desktop, Android, iOS |
| Pixel Hero Warfare | pixel-hero-warfare | https://www.crazygames.com/game/pixel-hero-warfare | Desktop |
| 3D Underground Car Parking | 3d-underground-car-parking | https://www.crazygames.com/game/3d-underground-car-parking | Desktop |
| Cards Keeper | cards-keeper | https://www.crazygames.com/game/cards-keeper | Desktop |
| Military Capitalist | military-capitalist | https://www.crazygames.com/game/military-capitalist | Desktop |
| Sokoban | sokoban | https://www.crazygames.com/game/sokoban | Desktop, Android, iOS |
| Transporter Hot Pursuit | transporter-hot-pursuit | https://www.crazygames.com/game/transporter-hot-pursuit | Desktop |
| Once Upon A Coma | once-upon-a-coma | https://www.crazygames.com/game/once-upon-a-coma | Desktop |
| Tanko.io | tanko-io | https://www.crazygames.com/game/tanko-io | Desktop |
| Tetris with Physics | tetris-with-physics | https://www.crazygames.com/game/tetris-with-physics | Desktop |
| LazerGrrl | lazergrrl | https://www.crazygames.com/game/lazergrrl | Desktop |
| Drift Club | drift-club-3d | https://www.crazygames.com/game/drift-club-3d | Desktop |
| Shoot Your Nightmare: Halloween Special | shoot-your-nightmare-halloween | https://www.crazygames.com/game/shoot-your-nightmare-halloween | Desktop |
| The Evolution of Trust | the-evolution-of-trust | https://www.crazygames.com/game/the-evolution-of-trust | Desktop |
| Silent Insanity Psychological Trauma | silent-insanity-p-t-psychological-trauma | https://www.crazygames.com/game/silent-insanity-p-t-psychological-trauma | Desktop |
