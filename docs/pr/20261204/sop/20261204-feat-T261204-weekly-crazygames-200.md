# PR：CrazyGames 本周新增200款与发布

## 背景/目标
以最新origin/main 22ce16a6592f6940062da1d16930f62e32400f2b的2183款目录为增量基线，启动全新批次，目标净增200个不同且明确允许嵌入的游戏。

## 只读预检
- 问题：上一批200款已完成；本次需要独立的新批次及真实增量。
- 已做尝试：阅读AGENTS、SOP、上轮审阅单与报告、导入器、构建器及增量/线上验证器；主目录干净，main/spike/origin一致。
- 定位：import_crazygames_embed_games.py负责真实分类/标签发现、明确许可、来源事实和四类身份去重及iframe响应链；三个构建脚本生成产物；validate_crazygames_release.py执行增量和线上审计。
- 待完成：抓取、构建、回归、全目录与增量审计、浏览器抽查、合并推送、对应SHA部署及正式域名验证。

## 方案与影响范围
隔离worktree内安装依赖，执行--limit 200 --discover-categories新批次，必要时只续跑本批未完成记录。保留Playhop过滤、退役路由与sitemap排除；生成本地320×200 WebP及真实来源操作/设备信息，顺序重建静态站点、SEO和sitemap。

## 验证方式/结果
已完成净增200（2183→2383）、200张WebP、完整来源与iframe响应链审计；完整构建后51项回归通过。2429 HTML、155815内部引用、canonical/FAQ/JSON-LD、2423条XML/TXT一致性均通过。浏览器首页/目录/分类与3新页通过，Flappy Dunk进入实际教程，Trust显示启动界面。新增官方robots/sitemap分页及来源游戏候选发现，两个新回归用例通过。基线完整目录与运行证据保存在/Users/bjit208/.codex/automations/btw-game-200/runs/20261204T010000Z/。

## 风险与回滚
第三方许可与可用性可能变化。HTTP地址检查和播放器抽查不代表逐款完整试玩。失败只进行有证据的修复；必要时revert本次main合并提交后重新发布。
