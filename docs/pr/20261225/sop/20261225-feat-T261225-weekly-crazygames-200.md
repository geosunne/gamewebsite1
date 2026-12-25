# PR：本周 CrazyGames 独立新增批次

## 背景/目标
从最新 origin/main affe4f44、2783款目录起算，目标净增200。

## 只读预检
- 问题：上一批已完成200，不可计入本周新增。
- 已做尝试：读取AGENTS、SOP、上轮审阅及运行记录，主目录干净；spike/fullstack同步最新origin/main后建立任务worktree。
- 定位：import_crazygames_embed_games.py负责官方分类/标签/分页/sitemap候选、许可、四类身份去重及iframe响应检查；三步构建与validate_crazygames_release.py负责静态和线上审计。
- 未完成：全新导入、构建回归、本地审计、浏览器、合并推送、Cloudflare和正式站核验、Google及Bing提交。

## 方案/影响范围
仅在隔离worktree安装、抓取、构建与验证。保留最新SEO/noindex、埋点、专题、旧目录及排除/退役规则。新增真实来源、操作及320×200 WebP。基线日期指纹按真实页面校准，避免纯构建日期漂移。

## 验证方式/结果
全新批次净增200（2783→2983）。48文件语法、9套68项回归和完整构建通过；3047 HTML、268308内部引用、200张320×200 WebP、canonical/FAQ/JSON-LD及2649条XML/TXT一致性通过。来源/嵌入证据全200通过。旧游戏详情零差异，基线日期指纹无过期项。浏览器本地入口及3新详情通过，Math Duck启动菜单、Dessert Maker Level1启动画面；没有逐款完整试玩。运行证据：/Users/bjit208/.codex/automations/btw-game-200/runs/20261225T010000Z/。

## 风险与回滚
来源许可和可用性可能变化，地址检查与播放器抽查不等同逐款完整试玩；必要时回退本轮发布提交。
