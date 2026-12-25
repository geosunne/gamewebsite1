# BTW game 每周 CrazyGames 更新

日期：2026-12-25。实时origin/main基线：`affe4f44ec726c696d11358c9d719e0e82fbce4a`，2783款；记录于2026-12-25T01:00:46Z。

## 本批结果
执行全新 `python3 import_crazygames_embed_games.py --limit 200 --discover-categories`，没有resume。相对本轮2783款基线净新增200，目录总数2983。扫描184个实际分类/标签，再沿官方robots/sitemap取得712列表和5091游戏来源地址。检查1088候选，淘汰888：未开放嵌入811、重复身份41、缺来源20、缺完整操作6、HTTP429限流10；限流项跳过，未绕过限制；列表扫描错误0。

## 来源与质量
200款明确allowEmbed=true，来源ID/标题/slug/iframe去重、来源事实/核对时间/完整操作/设备和200条iframe HTTP200/HTML/HTTPS/重定向/XFO/CSP响应检查通过，保留Playhop过滤。设备Desktop200/Android120/iOS49仅来源标注。全部200张本地320×200 WebP已通过格式、尺寸与源图/部署图一致性审计。

## 构建与验证
顺序执行generate_static_pages.py --data-file static_html/all_games.json、optimize_seo.py、update_sitemap.py，再执行回归与全站增量审计。三步构建、48个Python文件语法与9套68项回归通过。3047 HTML、268308内部引用、200张新增图片、完整来源操作、FAQ/JSON-LD/canonical和2649条XML/TXT一致性通过。旧游戏详情零差异，保留397项sitemap排除、19项有效退役404和最新SEO/埋点/专题。基线页面日期指纹核对无过期项，无需重校。

## 发布与搜索提交
仅在全部本地检查与浏览器抽查通过后集成spike/fullstack及main、正常推送。按对应SHA核验Cloudflare部署和正式域名目录、新增页面/图片、canonical与sitemap后，分别提交Google sitemap与Bing IndexNow。按SHA保存时间、范围、数量与回执，平台接收不等于抓取或收录。

## 证据边界
来源事实和响应策略审计覆盖全部新增；Guns vs Zombies来源播放器经正常广告和Connection issues后，使用提供方Continue offline进入真实教程。本地首页/目录/Puzzle分类/逻辑专题/3新详情检查通过；Math Duck到达真实启动菜单，Dessert Maker经提供方离线入口到达Level 1真实启动画面。没有逐款完整试玩。所有安装、抓取、构建和测试均在隔离worktree执行。

完整运行证据：`/Users/bjit208/.codex/automations/btw-game-200/runs/20261225T010000Z/`。
