# BTW game GA4 + Search Console + GEO 全面数据诊断与操作记录

日期：2026-12-07。
数据来源：GA4（`a368257652p504870233`）过去 28 天（2026-11-09 至 2026-12-06）与 Google Search Console（`sc-domain:btwgame.com`）过去 90 天及索引覆盖报表。

---

## 一、已在后台完成的实操动作

1. **GA4 关键事件（Key Events）配置完成**
   - 在 **GA4 管理 → 数据显示 → 事件** 中新建并以代码事件方式标记为关键事件：
     - `game_play_start`（进入游戏播放核心动作）
     - `game_play_engaged`（有效游玩满 30 秒核心留存转化）
   - 配合阶段三已上线的 `static/assets/js/analytics.js` 与生产域名守卫，后续可直接按渠道、页面、国家核算真实游玩转化率。
2. **Google Search Console 索引与 Sitemap 核验 & 主动提审**
   - 确认最新 `https://btwgame.com/sitemap.xml`（2026-12-07）已成功读取全部 **2,425** 个网页。
   - 已对以下 4 个核心页面逐一通过实时抓取检测并成功提交 **「要求建立索引」**：
     - `https://btwgame.com/`（新 H1 / Title / 统一导航）
     - `https://btwgame.com/best/unblocked-games`
     - `https://btwgame.com/best/two-player-games`
     - `https://btwgame.com/best/io-games`
3. **Cloudflare 侧核验边界**
   - `ego-lite` 当前未处于 Cloudflare 登录态（停留在登录页）。但结合 GSC 官方抓取统计（Googlebot 92% HTTP 200、0% 403/5xx）以及线上 `robots.txt` 与 5 大 AI 爬虫实测（全 200、无 Cloudflare Managed content 覆写）和 GA4 已有 36 次 ChatGPT 引荐会话，当前线上不存在明显爬虫误拦。

---

## 二、GA4 核心流量与变现现状（过去 28 天：11/9–12/6）

| 渠道 | 会话数 | 占比 | 感兴趣会话数 | 互动率 | 单次会话事件数 | 平均互动时长 | 广告收入 | 收入占比 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **AI Assistant (`chatgpt.com`)** | **36** | 1.07% | 24 | **66.67%** | **11.75** | 10 秒 | **\$3.27** | **38.62%** |
| **Organic Search** | **48** | 1.42% | 28 | **58.33%** | **11.19** | 21 秒 | **\$1.29** | **15.29%** |
| Direct | 3,278 | 97.27% | 162 | 4.94% | 3.67 | 2 秒 | \$2.55 | 30.15% |
| Unassigned / Referral / Social | 19 | 0.57% | 5 | 26.3% | 4.5 | - | \$1.35 | 15.95% |
| **总计** | **3,370** | 100% | 218 | 6.47% | 3.88 | 2 秒 | **\$8.45** | 100% |

### 关键发现
1. **GEO / AI 搜索是当前 ROI 最高的变现引擎**：`AI Assistant`（主要来自 `chatgpt.com`，另有 `doubao.com` 引荐）仅占 1.07% 的会话，却贡献了 **38.62% 的总广告收入（\$3.27）** 和 **66.67% 的最高互动率**——证明阶段一、二落地的 `llms.txt`、`llms-full.txt` 与边缘 `Accept: text/markdown` 方向完全押中了核心增长点。
2. **Direct 流量存在大量低互动噪音**：活跃用户中 Singapore 占 **2,713 / 3,339（81.3%）**，人均仅 1.09 页、平均互动时长 2 秒、互动率 4.94%，高度疑似自动化脚本/代理探测流量。评估真实运营效果时，应在 GA4 中排除 Singapore Direct 或聚焦 **Organic Search + AI Assistant + 互动会话（218 次）**。
3. **真实用户地域分布（排除新加坡后）**：China（274，含部分本地/测试访问，阶段三已屏蔽 `localhost`）、**United States（90）**、**Brazil（43）**、**India（29）**、**Mexico（18）**、**Germany（13）**。其中英语（美/印）与拉美（巴西葡语 43 + 墨西哥西语 18）是未来高潜地域。
4. **站内热门游戏页与历史退役回流**：Top 浏览页面为 `/`（172）、`/games`（39）、`/games/bloxdhop-io`（20）、`/games/cuberealm-io`（16）、`/games/stick-war`（16）、`/games/cuphead`（15）、`/categories/beauty`（10）、`/games/bloxd-io`（10）、`/games/capybara-clicker`（10）、`/games/epic-mine`（10，平均停留 8 分 53 秒——已退役但仍有忠实回访）。

---

## 三、Google Search Console 深度诊断

### 1. 索引瓶颈（核心痛点）
- **已建立索引**：**166 页**（仅占 2,425 提交页的 **6.8%**）
- **未建立索引**：**1,920 页**
  - `已找到 - 目前尚未建立索引`：**1,206 页**
  - `已檢索 - 目前尚未建立索引`：**687 页**（此前验证状态：失败）
  - `頁面會重新導向`：12 页；`替代頁面 (有適當的標準標記)`：7 页；`找不到網頁 (404)`：4 页；`轉址式 404`：**0 页**。

### 2. 搜索成效（过去 90 天）
- 总点击 **25 次**，总展示 **227 次**，平均 CTR **11%**，平均排名 **6.8**。
- 几乎全部点击来自品牌词（`btw games` 44 展示 / 3 点击、`btw game` 45 展示 / 2 点击），非品牌游戏词与分类词尚未起量——根源在于 93% 的页面尚未被 Google 编入索引。

### 3. Googlebot 抓取统计（过去 90 天）
- 總檢索要求 **5,400 次**，平均响应时间 **145 ms**，`btwgame.com` (3,921) 与 `www.btwgame.com` (1,321) 均状态正常（**彻底排除了此前担心的 Cloudflare 拦截 Googlebot 风险**）。
- 响应分布：**200 OK 占 92%**、301 占 5%、DNS 错误 3%、404 < 1%。
- 抓取目的：**重新整理 97%，发现新页仅 3%**；历史遗留子域名 `jira.btwgame.com`（158 次）与 `confluence.btwgame.com`（4 次）仍在产生 DNS 抓取错误。

---

## 四、数据驱动的下一步高 ROI 行动建议

1. **攻克「已抓取未建立索引（687 页）」与「已发现未索引（1,206 页）」**
   - 阶段一至三已修复最核心的 3 个诱因（98.3% 模板化标题重构、`games.html` -80% 与大分类页 -62% 瘦身、全站页脚与 `BreadcrumbList` 强化、55 款热门游戏真实操作说明补全）。
   - **短期观察（2–4 周）**：重点观察 GSC 抓取统计中的「发现方式」占比是否从 3% 上升，以及「已建立索引」是否从 166 页突破 500+ 页。
   - **精简低质量薄页**：对于长期缺失 `controls` 且无明确来源玩法说明的剩余 548 款游戏，建议分批按热度核验补全，或对无法确认来源的薄页评估 `noindex` / 移出 `sitemap.xml`，把有限的抓取预算集中给高质量游戏与专题页。
2. **放大第一大变现渠道（GEO / AI Assistant）**
   - 目前 ChatGPT 单会话收入远超其他渠道；建议对站内 Top 20 热门游戏页（如 `bloxdhop-io`、`cuberealm-io`、`stick-war`、`cuphead`、`capybara-clicker`、`space-waves` 等）进一步充实原创玩法攻略与实测问答，并在后续考虑把 Top 50 热门游戏也纳入边缘 `Accept: text/markdown` 协商。
3. **清理历史子域名 DNS & 排查退役高留存游戏**
   - 核查并清理已废弃的 `jira.btwgame.com` / `confluence.btwgame.com` DNS 或外部链接，消除 GSC 抓取统计中的 3% DNS 错误。
   - 核查 `epic-mine`（仍有老玩家回访且停留 8 分 53 秒）及 `bloxd-io` / `bloxdhop-io`（两个近似 slug 均在 Top 10）是否有可用的合法可嵌入替代源或需明确页面差异。
4. **暂缓多语言，先做索引与英语起量**
   - 当前除英语（美/印）外，巴西（43）和墨西哥（18）初现信号，但整体自然搜索盘子仍处于 166 页索引冷启动阶段；建议待英语核心索引突破 800+ 页、自然搜索日点击起量后，再优先上线 `/pt/`（葡语）与 `/es/`（西语）核心聚合页。

---

## 五、Cloudflare 后台实测核查（2026-12-07 补充）

1. **Agent Readiness 扫描结果**：**Level 1（Quick Wins）5 / 5 满分通关**（`Last scanned 现在`）。Level 2 仅余可选项（`Link Headers`、`API Catalog`、`Auth.md`）。
2. **AI Crawl Control 真实爬虫与检索（全线绿灯、0 误拦）**：
   - 近 7 天总 AI/搜索爬虫请求 **24.82k（+28.9%）**，其中 **23.23k 返回 HTTP 200**，`Robots.txt violations` 为 **0**。
   - 近 24 小时明细：`GPTBot` 1.22k/0 拦、`ClaudeBot` 215/0 拦、`Googlebot` 165/0 拦、`OAI-SearchBot` 160/0 拦、`Amazonbot` 145/0 拦、`BingBot` 137/1、`Baidu` 83/0、`ChatGPT-User` 5/0、`PerplexityBot` 2/0。
   - 近 24 小时 **AI Answer retrievals（AI 实时答案检索）**：**178 次（+304.55%）**，其中 OpenAI 176 次（+300%）、Perplexity 2 次；**Demand signals（受阻需求）为 `0`**。
3. **Bot 策略与 1010 原因定位**：
   - `Bot fight mode` = **OFF**，`AI Labyrinth` = **OFF**；
   - `Browser integrity check` = **ON** —— 解释了此前 `crawler-access-followup.md` 中 Python `urllib` 收到 Cloudflare 1010/403 的原因，但不影响已验证的 Googlebot 与主流 AI 爬虫。
4. **DNS 与主机名分流问题（高价值发现）**：
   - Cloudflare DNS 仅含 3 条干净记录（`btwgame.com`、`www.btwgame.com` CNAME 至 `gamewebsite1.pages.dev` + Google 验证 TXT），无 `jira`/`confluence` 残留。
   - **关键隐患**：实测 `https://www.btwgame.com/` 直接返回 **`HTTP 200`**（未做 301 重定向至 `https://btwgame.com/`），导致 GSC 中 `www.btwgame.com` 消耗了 **1,321 次（~25%）** Googlebot 抓取预算，同时也分散了 Cloudflare AI Answer 检索信号。建议立即在 Cloudflare **Rules → Redirect Rules** 新增 1 条 `www.btwgame.com` → `https://btwgame.com` 的 **301 永久重定向**。
