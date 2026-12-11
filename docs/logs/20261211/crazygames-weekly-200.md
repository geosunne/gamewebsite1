# BTW game 每周 CrazyGames 更新

日期：2026-12-11。基线：`ef76902f1c6e80c8cfc1dc4744540bc4a5c65fec`，记录于 2026-12-11T00:57:41Z。

## 本批结果
本次执行全新 `python3 import_crazygames_embed_games.py --limit 200 --discover-categories`，未使用 resume。目录由2383款增至2583款，净新增200款不同游戏。CrazyGames来源1265款，33分类，23长尾专题。

扫描185个真实分类/标签，并沿官方robots/sitemap扩展到690个公开列表地址和4919个游戏来源地址；共检查1012个候选。淘汰812个：未开放嵌入749、重复身份36、缺来源20、缺完整操作6、HTTP429限流1。限流候选已跳过，未绕过提供方限制。列表扫描错误0。

## 来源与质量
全部200款明确 allowEmbed=true，来源ID、标题、slug、iframe四类身份均与本轮基线及新增集合去重；来源、核对时间、设备标注、完整原始操作说明与指南均保留。200条iframe响应链通过HTTP200、HTML、HTTPS/重定向、X-Frame-Options和CSP frame-ancestors检查。保留Playhop过滤。

新增200张本地320×200 WebP，源图与发布图一致。来源设备标注为Desktop200、Android81、iOS68；不是逐设备兼容实测。

## 构建与验证
按顺序执行生成静态页、SEO优化和sitemap更新；语法检查及9套67项回归全部通过。增量审计确认旧游戏身份、iframe和缩略图未被意外改写，全部200新详情和图片存在，详情页集合与2583款目录一致。

全站2647个HTML、218050个内部链接/资源引用、canonical、来源操作、可见FAQ与FAQPage/VideoGame均通过。sitemap.xml与sitemap.txt的2594条地址集合及顺序一致。保留52项sitemap排除、23项退役清单（当前生成19项边缘404，按有效目录自动剔除恢复项）、最新长尾专题、Markdown内容协商及分析埋点。

浏览器本地首页、目录、Puzzle分类、逻辑益智专题、Sort Parking、MineClicker、Emerland详情已抽查。Sort Parking加载到真实How to play教程；其余播放器观察以运行证据中的截图为准。没有逐款完整试玩。

## 发布与核验
发布前检查通过后，按项目SOP合并到spike/fullstack及main并正常推送；由既有Cloudflare Pages Git集成部署。具体main SHA、对应Cloudflare回执、正式域名全部200新页/图片及目录、sitemap、canonical验证结果保存至运行证据，不能把push成功当作部署成功。

## 证据
完整基线、导入日志、嵌入响应审计、构建/回归记录、增量审计、浏览器截图和后续部署回执位于 `/Users/bjit208/.codex/automations/btw-game-200/runs/20261211T010000Z/`。全部安装、抓取、构建、测试和文档改动在隔离worktree内完成；不提交环境、数据库、虚拟环境、备份或凭据。
