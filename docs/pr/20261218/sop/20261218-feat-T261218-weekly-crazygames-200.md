# PR：本周 CrazyGames 独立新增批次

## 背景/目标
从最新 origin/main c8cb7376、2583款目录起算，目标净增200。

## 只读预检
- 问题：上一批已完成200，不可计入本周新增。
- 已做尝试：读取AGENTS、SOP、上轮审阅及运行记录，主目录干净；spike/fullstack同步最新origin/main后建立任务worktree。
- 定位：import_crazygames_embed_games.py负责公开分类/标签/分页/sitemap、许可、四类身份去重与iframe响应检查；三步构建及validate_crazygames_release.py负责静态和线上审计。
- 未完成：全新导入、构建回归、本地审计、浏览器、合并推送、Cloudflare和正式站核验、Google及Bing提交。

## 方案/影响范围
仅在隔离worktree安装抓取构建验证；保留旧目录、最新埋点、专题及排除/退役规则。新增事实来源和320×200 WebP。

## 验证方式/结果
完成全新批次净增200（2583→2783）、来源和iframe证据、200张WebP审计。顺序构建及43文件语法、9套67项回归通过；2847 HTML、234047内部引用、canonical/FAQ/JSON-LD及2794条XML/TXT一致性通过。按真实基线校准过期日期指纹，旧游戏详情无差异。浏览器本地入口和3新详情通过，Penalty Kick Wiz真实启动菜单、Mini Flips仍加载。未修改导入器、构建代码或埋点。运行证据：/Users/bjit208/.codex/automations/btw-game-200/runs/20261218T010430Z/。

## 风险与回滚
来源许可/可用性会变化，地址检查和少量播放器观察不等同逐款完整试玩。必要时回退本轮发布提交。
