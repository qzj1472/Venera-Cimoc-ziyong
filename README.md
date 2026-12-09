# Venera / Cimoc 自用图源聚合

跨仓库去重、分类和访问检查；目标为 Venera 与原版 Cimoc Android。当前提供可在线获取的客户端格式，阅读链路尚未在实际 APK 验收。

## 直接导入

| 客户端 | GitHub 原始入口 | 国内网络候选镜像 |
| --- | --- | --- |
| Venera 总索引 | [https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/index.json](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/index.json) | [https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/mirror.json](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/mirror.json) |
| 原版 Cimoc Android | [https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/cimoc/sourceBaseUrl.json](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/cimoc/sourceBaseUrl.json) | [https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/cimoc/sourceBaseUrl.json](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/cimoc/sourceBaseUrl.json) |

Venera：漫画源 → 漫画源列表／源仓库 → 填入索引 URL → 刷新并安装。原版旧 Venera 只保存一个列表地址；支持多个仓库的衍生版本可分别添加分类索引。客户端版本须满足每个条目的 minAppVersion。

Cimoc：源更新／导入入口粘贴完整 sourceBaseUrl.json URL，使用你提供下载渠道的 Android 版。不同版本界面名称可能不同。该文件保持原有配置 key 和值类型；它更新既有解析器配置，不能凭空安装 Kotlin/APK/WASM/JS 解析器。

镜像属于第三方服务，提供的是订阅文件访问路径，不代表漫画网站在国内可读。请以 docs/distribution-check.json 的逐入口结果和时间为准。

## Venera 分类索引

| 分类 | 条目数 | 原始入口 | 镜像入口 |
| --- | ---: | --- | --- |
| 全部 | 124 | [导入](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/all/index.json) | [镜像](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/all/mirror.json) |
| 国内平台 | 9 | [导入](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/china/index.json) | [镜像](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/china/mirror.json) |
| 中文 | 82 | [导入](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/chinese/index.json) | [镜像](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/chinese/mirror.json) |
| 国际／其他语言 | 26 | [导入](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/international/index.json) | [镜像](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/international/mirror.json) |
| 日文／生肉候选 | 5 | [导入](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/japanese/index.json) | [镜像](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/japanese/mirror.json) |
| 韩文／生肉候选 | 1 | [导入](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/korean/index.json) | [镜像](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/korean/mirror.json) |
| 成人 | 17 | [导入](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/adult/index.json) | [镜像](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/adult/mirror.json) |
| 混合分级 | 11 | [导入](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/mixed/index.json) | [镜像](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/mixed/mirror.json) |
| 上游标注全年龄 | 0 | [导入](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/safe/index.json) | [镜像](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/safe/mirror.json) |
| 分级未确认 | 96 | [导入](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/unknown-rating/index.json) | [镜像](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/unknown-rating/mirror.json) |
| 画廊／写真／插画 | 20 | [导入](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/gallery/index.json) | [镜像](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/gallery/mirror.json) |
| 自建服务 | 3 | [导入](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/self-hosted/index.json) | [镜像](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/self-hosted/mirror.json) |
| 检查主机直连有响应 | 52 | [导入](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/direct/index.json) | [镜像](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/direct/mirror.json) |
| 检查主机代理有响应 | 0 | [导入](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/proxy/index.json) | [镜像](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/proxy/mirror.json) |
| 需要验证／登录 | 0 | [导入](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/verification/index.json) | [镜像](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/verification/mirror.json) |
| 访问失败／待复核 | 72 | [导入](https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/attention/index.json) | [镜像](https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/venera/attention/mirror.json) |

分类可交叉：中文语言不代表中国大陆站点；日文／韩文标签仅为原文候选，不按站名断定生肉。没有确认分级的保留未知，不能当全年龄。空分类表示尚无可发布的目标客户端实现，其他生态参考项仍保留在完整目录。

Cimoc 使用完整配置；[Cimoc 分类表](catalog/cimoc.csv)用于查看 key、角色、分级和访问状态，不将服务器、兼容别名、开关误算成独立图源。

## 当前覆盖与状态

- Venera：124 个去重后的实现；1 个本项目新增源、20 个 Apache-2.0 转换源随仓库提供，103 个通过上游脚本 URL 导入。
- Cimoc：155 项兼容配置。基线为 miuscapp 公开配置；保留原站点地址，仅将两个更新回退字段指回本仓库。
- 跨生态参考目录：8542 条记录；格式不兼容的条目标记 reference-only，不混入客户端索引。
- 访问成功只证明当时取得响应；搜索、详情、章节、图片和实际宿主阅读分别验收。当前实际 APK read-verified 数量为 0；适配环境的搜索到图片抽测见 [运行记录](docs/runtime-smoke.json)。
- 失败源保留原因及镜像/HTTPS修复线索，不根据一次失败直接删除，也不把未经解析验证的替代域名写进 Cimoc。

## 列表、分类与修复

- [Venera 分类目录](catalog/venera.csv)、[完整 JSON](catalog/venera.json)
- [同站/同 key 备选及选择记录](catalog/venera-alternatives.json)
- [所有生态候选分类](catalog/all-sources.csv)、[完整 JSON](catalog/all-sources.json)
- [精确 URL 分组](catalog/endpoint-groups.json)
- [Cimoc 配置分类](catalog/cimoc.csv)、[上游原配置](cimoc/upstream-original.json)
- [失败项与修复证据](data/repair-evidence.json)
- [参考仓库与许可说明](REFERENCES.md)
- [转换与验收边界](docs/COMPATIBILITY.md)

## 自动更新

GitHub Actions 每日获取配置内上游索引和脚本，验证语法与格式，重新去重分类并生成导入文件；生成或验证失败则不提交，现有发布文件保留。手动运行 workflow_dispatch 可立即刷新。首次推送后的 Actions 状态应在仓库 Actions 页面查看。

本地使用 Python 3.11+ 与 Node 20+：npm ci，然后 python tools/refresh.py，再 npm run build、npm run validate、npm test。站点访问抽测独立于脚本分发测试；data/site-status.json 每条带时间与路由。新源无访问证据时标未验证。

## 归属

感谢参考仓库的作者和贡献者。自有工具遵循根 LICENSE；upstream/venera 与 venera/scripts 的 20 个转换源遵循 Apache-2.0，保留 SPDX 与上游 URL，见 licenses/Apache-2.0.txt、THIRD_PARTY_NOTICES.md。未检测到明确再分发许可的脚本只引用上游地址。漫画内容权利与图源代码许可分别处理。


镜像索引的安装链接同步改写为镜像路径；上游脚本内部的自更新地址仍可能使用 GitHub，需要可访问的网络。

每日北京时间 10:17 触发任务，还检查已发布 Venera/Cimoc 的已知主页，记录在 [最新主页检查](docs/last-health.json)。分类反映最近检查主机的结果；Actions 没有代理时，代理分类可能为空。本地可运行 python tools/health.py 后重新 build。Cimoc 的分类 JSON 位于 catalog/cimoc-categories，仅供查看，导入始终使用完整配置。

可直接打开 [修复记录](docs/REPAIRS.md)、[仓库 Actions](https://github.com/qzj1472/Venera-Cimoc-ziyong/actions) 和 [公共分发检查](docs/distribution-check.json)。
