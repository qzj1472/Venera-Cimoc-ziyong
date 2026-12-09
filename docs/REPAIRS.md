# 访问问题与处理结果

2026-12-09 本机检查；网络位置未由独立探针验证。

| 问题 | 处理 | 证据与边界 |
| --- | --- | --- |
| 老 GitCode Cimoc 地址返回登录页 | 使用新 raw.gitcode.com 地址抓取，并发布自己的完整兼容配置 | data/feed-research.json；HTTP 200 登录 HTML 不算配置成功 |
| Venera 镜像脚本部分返回 HTTP 421 | 抓取失败时回退同仓库、同分支、同路径的 GitHub raw；索引使用成功下载地址 | docs/last-refresh.json、data/venera-candidates.json；本轮 271 个脚本刷新成功 |
| 只镜像索引时，源脚本仍指向 raw | 增加 mirror.json，安装脚本链接同步改写镜像路径 | venera/mirror.json；脚本内部的更新与网站请求仍取决于源自身实现 |
| 上游索引 key 与实际脚本不一致 | 静态解析源类字段，按真实 key 和已确认别名去重 | tools/inspect.mjs、catalog/venera-alternatives.json |
| 非中文原文源覆盖缺口 | 新增 NAVER 韩文公开免费章节源 | docs/runtime-smoke.json：搜索、详情、章节、图片字节抽测通过 |
| 旧网站 HTTP 或域名失效 | 保存 HTTPS、上游 mirrorUrls 候选；未验证解析器兼容时不改原配置 | data/repair-evidence.json，verified_fallbacks 仅表示取得 HTTP 响应，不表示已修复阅读 |

包子、禁漫、Senkuro 等候选域名有响应，但不据此批量替换原版 Cimoc 的解析器地址。不同镜像可能有不同接口、签名、图片域名或网页结构。原版 Cimoc 需要针对实际 APK 内置解析器逐个验证；当前没有设备环境，这部分明确保留未验收状态。

每日 Actions 检查已发布源的已知主页，结果在 docs/last-health.json。主页成功与实际搜索阅读分开记录。失败不会删除旧脚本；上游获取失败保留上次快照，避免一次网络抖动清空订阅。
