# BTW game Long-Tail Keyword 内容矩阵重建记录

日期：2026-12-07

## 1. 重建目标与策略

此前 `btwgame.com` 的 `/best/*` 仅包含 8 个偏宽泛的大词页面（`free-online-games`、`unblocked-games`、`quick-games` 等），且底层 `select_best_games()` 仅按一级大分类粗筛，导致：
- 难以在 Google / Bing 与高权重聚合站（Poki / CrazyGames / Y8）正面争夺头词；
- 站内 2,383 款游戏的细分长尾需求（漂移赛车、卡车模拟、火柴人、僵尸射击、越狱逃脱、老爹做饭、纸牌麻将、单手纯鼠标、解压治愈等）缺乏独立承接页；
- 详情页与专题页之间缺少双向内链闭环。

本次基于 `static_html/all_games.json` 全量 2,383 款游戏的真实标签、标题与玩法分布，重构为 **3 大意图支柱 × 23 个高意图长尾专题页**（保留全部 8 个既有 `/best/*` 规范地址不产生 404，并新增 15 个高精准长尾专题页）。

## 2. 长尾内容矩阵清单（23 页）

### 支柱一：Play Style & Device Guides（玩法场景与设备，10 页）
1. `/best/free-online-games` — 总导航枢纽页（展示全站 3 支柱矩阵）
2. `/best/unblocked-games` — Chromebook / 浏览器免安装 HTML5 合集
3. `/best/browser-games-for-school` — 课间 / 校园友好短局合集（过滤血腥/恐怖/枪战）
4. `/best/quick-games` — 5 分钟快速短局合集
5. `/best/mobile-browser-games` — 手机/平板触屏免装 App 合集
6. `/best/no-download-games` — 即开即玩免下载 HTML5 合集
7. `/best/two-player-games` — 同屏双人单键盘（WASD + 方向键）合集
8. `/best/io-games` — 免费 `.io` 多人竞技场合集
9. `/best/one-hand-mouse-only-games` *(NEW)* — 单手纯鼠标 / 触控板合集
10. `/best/cozy-relaxing-browser-games` *(NEW)* — 治愈解压 / 无压力摸鱼合集

### 支柱二：Racing, Stunt & Action Niches（竞速特技与动作细分，7 页）
11. `/best/drift-car-games-online` *(NEW)* — 3D 漂移赛车合集
12. `/best/truck-driving-simulator-games` *(NEW)* — 卡车驾驶模拟 / 越野大卡车合集（承接 Bing 已有曝光词）
13. `/best/3d-car-stunt-ramp-games` *(NEW)* — 3D 汽车特技与超级坡道合集
14. `/best/bike-and-moto-stunt-games` *(NEW)* — 越野摩托与 BMX 特技合集
15. `/best/stickman-games-online` *(NEW)* — 火柴人战争 / 格斗 / 跑酷合集
16. `/best/zombie-survival-shooter-games` *(NEW)* — 3D 僵尸生存与射击合集
17. `/best/ragdoll-physics-sandbox-games` *(NEW)* — 搞笑布娃娃物理沙盒合集

### 支柱三：Puzzle, Escape, Cooking & Classics（益智逃脱烹饪与经典，6 页）
18. `/best/prison-and-room-escape-games` *(NEW)* — 越狱与密室逃脱合集
19. `/best/papas-cooking-restaurant-games` *(NEW)* — 老爹系列与餐厅烹饪（免 Flash）合集
20. `/best/free-solitaire-and-mahjong-games` *(NEW)* — 经典纸牌 Solitaire 与麻将合集
21. `/best/brain-teaser-logic-puzzle-games` *(NEW)* — 成人/学生脑筋急转弯与逻辑解谜合集
22. `/best/idle-clicker-tycoon-games` *(NEW)* — 放置点击与大亨经营合集
23. `/best/bubble-shooter-and-match-3-games` *(NEW)* — 泡泡龙与三消方块合集

## 3. 架构升级要点

- **单一数据源**：抽离至 `longtail_matrix.py`，同时驱动 `generate_static_pages.py` 与 `update_sitemap.py`。
- **三层精准匹配引擎**：`score_game_for_collection()` 按「标题/slug 精确命中（Tier 3）> 多标签/描述命中（Tier 2）> 分类/单标签辅助（Tier 1）」叠加站内热度排序，消除泛品类混入。
- **GEO / 精选摘要结构化组件**：每个 `/best/*` 页面内置 `Top picks at a glance` 语义化对比表格（HTML `<table>` + Markdown 镜像表格），配合 `CollectionPage` + `ItemList` + `BreadcrumbList` + `FAQPage` JSON-LD。
- **全站双向内链闭环**：
  - 首页 `/` 按 3 大支柱展示全部 23 个长尾入口；
  - 33 个 `/categories/*` 分类页新增「Curated long-tail guides」精准指向对应细分专题；
  - **1,325 / 2,383（55.6%）** 款游戏详情页侧栏自动生成「Featured in collections」反向回链至其所属的 1–3 个长尾专题页。
- **边缘路由零新增配额消耗**：所有新增 `/best/*` 自动复用 Cloudflare `_routes.json` 的 `/best/*` 通配路由，全部支持 `Accept: text/markdown` 边缘内容协商。
