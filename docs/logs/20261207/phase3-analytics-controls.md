# BTW game 阶段三：GA4 核心交互埋点、本地流量过滤与热门游戏操作说明补全

日期：2026-12-07。

## 一、核心交付

1. **生产域名守卫（过滤本地与预览测试流量）**
   - 在 `generate_static_pages.py` 中新增 `render_ga_head_snippet()`，仅在 `btwgame.com` 与 `www.btwgame.com` 动态加载 `gtag.js` 并初始化 GA4。
   - 在 `localhost`、`127.0.0.1`、`*.pages.dev` 等开发/预览域名下自动设置 `window['ga-disable-G-SM7PBYVK97'] = true`，彻底阻断测试流量污染。
2. **统一前端交互事件埋点模块（`static/assets/js/analytics.js`）**
   - 移除 2,383 个游戏页内散落的无守卫 `game_view` 内联脚本，统一由 `analytics.js` 与 `body[data-page-type]` 属性驱动：
     - `game_view`：游戏详情页曝光（含 `game_slug`, `game_name`, `game_category`, `game_source`）
     - `game_play_start`：点击 `Play now`、`Fullscreen` 或首次聚焦进入游戏 `iframe` 时上报（每页会话最多 1 次）
     - `game_play_engaged`：触发 `game_play_start` 后在可见标签页停留满 30 秒上报（适合在 GA4 后台配置为 Key Event / 转化事件）
     - `game_fullscreen`：详情页新增 `Fullscreen` 按钮并上报全屏交互
     - `site_search`：顶部搜索提交与 `/games` 筛选框 600ms 防抖上报（过滤 <2 字符及重复词）
     - `category_click` / `best_guide_click` / `related_game_click` / `catalog_load_more` / `faq_toggle` / `source_link_click`
3. **高热度缺失 `controls` 真实来源核验与补全**
   - 新增可复用核验脚本 `verify_onlinegames_controls.py`，针对 Top 60 热门缺失 `controls` 的 `onlinegames.io` 游戏执行真实来源页核对（UTF-8 解码 + 支持单列/多列双人按键表）。
   - 核验确认 **55 款**真实操作说明写入 `catalog_fact_checks.json`（5 款来源无 Controls 区块，保持未确认不编造），全站缺失 `controls` 从 603 款降至 **548 款**，`catalog_fact_checks.json` 总核验条目提升至 **94 款**。

## 二、验证与边界

- 新增 `test_phase3_analytics.py`（含 Node.js 执行 `analytics.js` 验证本地屏蔽与全部核心事件去重逻辑），连同既有 7 套测试共 **63 项单元测试**全量验证。
- 尚未获取 `btwgame.com` 的 GA4 / Search Console 账户权限以拉取 28 天真实流量报表及地域分布；拿到真实地域数据后再评估是否针对 Top 非英语国家扩展多语言落地页与 `hreflang`。
