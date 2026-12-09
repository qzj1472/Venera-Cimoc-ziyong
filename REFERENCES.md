# 参考仓库

以下保留来源，不将跨生态源码当成已转换可用源。星数和更新时间为 2026-12-09 调研快照；最新运行状态另看 Actions。

| 仓库 | 生态 | 星数快照 | 用途 |
| --- | --- | ---: | --- |
| [keiyoushi/extensions-source](https://github.com/keiyoushi/extensions-source) | Mihon / Tachiyomi | 4966 | Kotlin；需语义移植或桥接 |
| [yuzono/tachiyomi-extensions](https://github.com/yuzono/tachiyomi-extensions) | Komikku / Mihon | 985 | 抽样源码相同；按来源去重 |
| [LittleSurvival/copymanga-copy20](https://github.com/LittleSurvival/copymanga-copy20) | Mihon | 3152 | 注意 extension API 1.6 |
| [cofedream/extensions-copymanga](https://github.com/cofedream/extensions-copymanga) | Mihon | 501 | 需逐源复核 |
| [Aidoku-Community/sources](https://github.com/Aidoku-Community/sources) | Aidoku | 662 | 当前 203 条发布记录；Rust/WASM |
| [0BlueYan0/aidoku-new-zh-sources](https://github.com/0BlueYan0/aidoku-new-zh-sources) | Aidoku | 48 | 发布 23 条，源码 source.json 22 份；按版本分别核实 |
| [suiyuran/aidoku-zh-sources](https://github.com/suiyuran/aidoku-zh-sources) | Aidoku | 918 | 星多但旧协议；优先新版 |
| [venera-app/venera-configs](https://github.com/venera-app/venera-configs) | Venera | 1024 | 33 条；现成脚本 |
| [handahao666-boop/venera_comic_source](https://github.com/handahao666-boop/venera_comic_source) | Venera | 374 | 64 条；含 20 个有迁移记录的 Mihon 转换源 |
| [meaninglesslyy/venera-config](https://github.com/meaninglesslyy/venera-config) | Venera | 77 | 29 条索引含公告等，不能直接等于源数 |
| [laincat/vensrc](https://github.com/laincat/vensrc) | VeneraX / Venera-Next | 50 | 重点参考；Release 主索引本次 24 条 |
| [Junkrat9527/venera-sources](https://github.com/Junkrat9527/venera-sources) | Venera | 23 | 121 条不是 121 个独立站点 |
| [kuiti/manga-source-index](https://github.com/kuiti/manga-source-index) | 跨生态元数据 | 8 | 数据与去重参考；旧结果须重测 |
| [haleydu-test/cimocUpdate](https://github.com/haleydu-test/cimocUpdate) | Cimoc Android 配置 | 8 | 小写 sourceBaseUrl.json 155 配置项；23 项含选择器 |
| [1074655144/cimoc-source](https://github.com/1074655144/cimoc-source) | Cimoc 配置修复 | 2 | 47 项精选版属于作者验证声明 |
| [diandianmi77/cimoc-sources](https://github.com/diandianmi77/cimoc-sources) | Venera | 1 | 当前索引 4 项，勿依描述计 47 |
| [fw6/cimoc-sources](https://github.com/fw6/cimoc-sources) | 墨卷 mojuan | 2 | 虽然仓库名 cimoc，实际 README 指向 mojuan |
| [TheNetsky/community-extensions](https://github.com/TheNetsky/community-extensions) | Paperback 0.8 | 38 | TypeScript；GPL；不可混用 0.9 API |
| [TheNetsky/netskys-extensions](https://github.com/TheNetsky/netskys-extensions) | Paperback | 255 | 仓库 push 新不代表各版本构建新 |
| [KotatsuApp/kotatsu-parsers](https://github.com/KotatsuApp/kotatsu-parsers) | Kotatsu | 326 | 已归档；1256 个注解定义，非全部可用 |
| [Nyora-Manga/nyora-data-driven](https://github.com/Nyora-Manga/nyora-data-driven) | Nyora / Kotatsu 衍生 | 6 | 1108 条记录；有 broken/customLogic 字段 |
| [Shebyyy/kotatsu-multi-parsers](https://github.com/Shebyyy/kotatsu-multi-parsers) | Kotatsu 衍生 | 20 | 需进一步验证实际维护范围 |
| [ChenX95/ZSComic](https://github.com/ChenX95/ZSComic) | 芝士漫画 | 216 | 有 data 地址但未展开私有格式 |
| [lin686/legado-comic-sources](https://github.com/lin686/legado-comic-sources) | 异次元 | 8 | 文件名含 legado 但实际异次元语法 |
| [aoaostar/legado](https://github.com/aoaostar/legado) | 阅读 Legado | 8382 | 只取 bookSourceType=2；快照含大量非漫画 |
| [youniaogu/MangaReader](https://github.com/youniaogu/MangaReader) | MangaReader | 2867 | 14 个 TS 插件，2025 后未见新 push |
| [manga-download/hakuneko](https://github.com/manga-download/hakuneko) | HakuNeko | 6448 | 1377 个连接器文件；近期活跃度低 |
| [dazedcat19/FMD2](https://github.com/dazedcat19/FMD2) | FMD2 | 1189 | 437 个 Lua 模块；仍更新 |
| [mikf/gallery-dl](https://github.com/mikf/gallery-dl) | gallery-dl | 20808 | 可作图片链路参考，不等于完整漫画源接口 |
| [Suwayomi/Suwayomi-Server](https://github.com/Suwayomi/Suwayomi-Server) | 服务端桥接 | 8172 | 桥接替代全量移植；需要部署服务 |
| [venera-app/venera](https://github.com/venera-app/venera) | 旧 Venera 客户端 | 11604 | 已归档 |
| [CyrilPeng/Venera-Next](https://github.com/CyrilPeng/Venera-Next) | 客户端 | 2782 | 仍更新 |
| [Kyosee/VeneraX](https://github.com/Kyosee/VeneraX) | 客户端 | 1237 | 仍更新 |
| [Haleydu/Cimoc](https://github.com/Haleydu/Cimoc) | 历史源码 | 4088 | GitHub 旧源码不能代表当前安卓版 |
| [manga-py/manga-py](https://github.com/manga-py/manga-py) | 下载器 | 522 | 已归档；README 指向 gallery-dl |

Venera 的脚本分发来自 data/venera-candidates.json，记录 SHA-256、索引 URL、实际 key 和版本；catalog/venera-alternatives.json 保留被选项及备选。

Cimoc 配置参考：


每个仓库的最近推送、归档状态、许可、分支与覆盖语言见 [研究数据](data/repositories.json)；星数仅用于发现优先级，不等于图源可用性。分发清单访问证据见 [feed-research.json](data/feed-research.json)。

- [cimoc-miuscapp](https://miuscapp.com/cimoc/sourceBaseUrl.json)
- [cimoc-top](https://www.cimoc.top/cimoc/sourc/master/raw/sourceBaseUrl.json)
- [cimoc-gitcode](https://raw.gitcode.com/Haleydutest/cupdate/raw/main/sourceBaseUrl.json)
- [cimoc-github](https://raw.githubusercontent.com/haleydu-test/cimocUpdate/main/sourceBaseUrl.json)

Keiyoushi → Venera 的 20 个已有移植来自 handahao666-boop/venera_comic_source，固定的原始 Kotlin 提交已保留在脚本首部。项目仅修改已分发脚本的自身更新 URL，使后续更新留在本仓库；原始快照保存于 upstream/venera。其余跨格式转换仍按站点和宿主接口逐个实现，未完成的不宣称可用。
