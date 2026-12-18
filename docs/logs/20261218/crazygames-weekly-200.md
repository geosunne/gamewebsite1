# BTW game 每周 CrazyGames 更新

日期：2026-12-18。实时基线：`c8cb73764fcb3a66d70f5f6e77b7507f2d6a80f4`，2583款；记录于2026-12-18T01:04:30Z。

## 本批结果
执行全新 `python3 import_crazygames_embed_games.py --limit 200 --discover-categories`，未使用resume。净新增200款，目标总数2783。扫描185个真实分类/标签，再沿官方robots/sitemap取得704个公开列表地址和5009个真实游戏地址。共检查1055候选，淘汰855：未开放嵌入791、重复身份37、缺来源20、缺完整操作6、HTTP429限流1。限流候选已跳过，没有绕过限制；列表扫描错误0。

## 来源与质量
全部200款明确allowEmbed=true，来源ID、标题、slug、iframe四类身份去重通过；真实来源、核对时间、完整原始操作与指南、设备标注保留。200条iframe响应链通过HTTP200/HTML、HTTPS与重定向、X-Frame-Options和CSP frame-ancestors检查。保留Playhop过滤。来源设备标注Desktop200、Android99、iOS70，不代表逐设备实测。

## 构建与验证
按序执行三步构建，语法检查43个Python文件、9套67项回归通过；增量审计覆盖2847 HTML和234047内部链接/资源引用。净新增200，目录2783，200张本地320×200 WebP，canonical/来源完整操作/FAQ/VideoGame及2794条XML/TXT一致性通过。

按本轮真实基线页面校准了上次埋点更新后过期的日期指纹，旧游戏详情没有内容差异或日期漂移；不将纯日期变化作为Bing实质更新。保留33分类、23专题、52项sitemap排除和19项有效边缘退役404。

浏览器本地首页、目录、Puzzle分类、逻辑专题、3个新增详情正常，图片无已完成加载的破损项；Penalty Kick Wiz进入实际启动菜单。Mini Flips停留加载，未确认完整可玩。

## 发布与搜索提交
仅在本地验证通过后集成spike/fullstack及main、正常推送，经既有Cloudflare Pages Git集成发布。对应main SHA的Cloudflare成功回执和正式域名全200新页面/图片、目录、sitemap、canonical均核验后，分别提交Google sitemap和Bing IndexNow。详细发布SHA、平台提交时间/范围/回执保存于运行证据，平台接收不代表抓取或收录。

## 证据边界
来源事实和HTTP响应检查覆盖全部新增；播放器只做少量抽查，没有逐款完整试玩。Dwarves来源播放器出现Connection issues，使用提供方Continue offline入口后进入真实启动菜单。所有安装/抓取/构建/测试和文档改动仅在隔离worktree执行。不提交.env、数据库、虚拟环境、抓取备份或凭据。

完整运行证据：`/Users/bjit208/.codex/automations/btw-game-200/runs/20261218T010430Z/`。
