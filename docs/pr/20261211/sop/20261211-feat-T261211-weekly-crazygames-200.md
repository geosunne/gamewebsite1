# PR：CrazyGames 本周独立批次与自动发布

## 背景/目标
以最新 origin/main `ef76902f1c6e80c8cfc1dc4744540bc4a5c65fec` 的 2383 款目录作为本次增量基线，启动全新批次，目标净增200个不同且明确允许嵌入的游戏。

## 只读预检
- 问题：旧批次已完成200，不能计入本周新增。
- 已做尝试：读取 AGENTS、SOP、上轮审阅单与运行记录、当前导入及构建审计流程；主目录干净，最新 main/origin 已一致，spike/fullstack 已同步。
- 定位：import_crazygames_embed_games.py 处理公开分类/标签/分页/sitemap、明确许可和四类身份去重以及 iframe 响应链；三步构建更新静态产物；validate_crazygames_release.py 执行增量与线上核验。
- 待完成：抓取、构建、回归、全站增量检查、浏览器抽查、合并推送与对应 SHA 的 Cloudflare / 正式域名核验。

## 方案与影响范围
隔离 worktree 内安装、抓取、构建和测试。保留23款退役路由清单、52项 sitemap 排除及最新23页长尾专题和分析埋点；不改变既有来源的身份与 iframe。新条目保留真实来源/设备/完整操作，生成320×200 WebP。

## 验证方式/结果
已完成全新批次净增200（2383→2583）、200条来源/iframe证据与200张WebP审计。顺序构建及语法通过，9套67项回归通过；2647 HTML、218050内部引用、canonical/FAQ/JSON-LD与2594条XML/TXT一致性通过。浏览器本地入口及3个新详情已抽查，Sort Parking到真实游戏教程。未修改导入器或构建代码。基线和运行证据保存在 `/Users/bjit208/.codex/automations/btw-game-200/runs/20261211T010000Z/`。

## 风险与回滚
第三方许可和可用性会变化；HTTP检查与少量播放器观察不能等同逐款完整试玩。若发布失败，只做有证据的修复或重试；必要时回退本轮 main 合并提交并重新发布。
