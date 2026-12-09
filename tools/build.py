import collections
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import urllib.parse


ROOT = Path(__file__).resolve().parents[1]
REACHABLE = {'direct-http-reachable', 'proxy-http-reachable', 'direct-python-http-reachable', 'proxy-python-http-reachable'}
DIRECT = {'direct-http-reachable', 'direct-python-http-reachable'}
GALLERIES = {'buondua', 'cosblay', 'cosplayrule34', 'cosplaytele', 'everiaclub', 'foamgirl', 'fourkhd', 'fourkhd_cosplay', 'guixiu_pic', 'jjcos', 'kiutaku', 'mitaku', 'ososedki', 'pic12345', 'twoimg_people', 'v2ph', 'xiutaku'}


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def write(path, value):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def csv_file(path, rows, fields):
    with (ROOT / path).open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        for row in rows:
            writer.writerow({key: json.dumps(value, ensure_ascii=False) if isinstance(value, (list, dict)) else value for key, value in row.items()})


def normalize(url):
    if not isinstance(url, str) or re.search(r'[\s{}$\\]', url):
        return ''
    try:
        parsed = urllib.parse.urlsplit(url)
        if parsed.scheme not in ('http', 'https') or not parsed.hostname or parsed.username or parsed.password:
            return ''
        host = parsed.hostname.lower().rstrip('.')
        authority = host
        if parsed.port and (parsed.scheme, parsed.port) not in (('http', 80), ('https', 443)):
            authority += ':' + str(parsed.port)
        return urllib.parse.urlunsplit((parsed.scheme, authority, parsed.path or '/', parsed.query, ''))
    except ValueError:
        return ''


def tags_for(languages, rating, region, media, status):
    tags = ['all']
    languages = [value.lower() for value in languages]
    if region == 'china':
        tags.append('china')
    if any(value.startswith('zh') for value in languages):
        tags.append('chinese')
    if region in ('international', 'japan', 'korea', 'taiwan') or any(value and value not in ('unknown', 'all', 'multi') and not value.startswith('zh') for value in languages):
        tags.append('international')
    if 'ja' in languages:
        tags.append('japanese')
    if any(value.startswith('ko') for value in languages):
        tags.append('korean')
    tags.append(rating if rating in ('safe', 'adult', 'mixed') else 'unknown-rating')
    if media in ('gallery', 'self-hosted'):
        tags.append(media)
    if status in DIRECT:
        tags.append('direct')
    elif status in REACHABLE:
        tags.append('proxy')
    elif status in ('needs-login', 'needs-browser-verification'):
        tags.append('verification')
    else:
        tags.append('attention')
    return tags


def source_origin(url):
    parsed = urllib.parse.urlsplit(url)
    match = re.match(r'/gh/([^/]+/[^/@]+)@([^/]+)/(.*)', parsed.path)
    if match:
        return 'https://raw.githubusercontent.com/' + match[1] + '/' + match[2] + '/' + match[3]
    return url


def mirror_index(index):
    rows = []
    for item in index:
        url = item['url']
        prefix = 'https://raw.githubusercontent.com/'
        if url.startswith(prefix):
            owner, repository, branch, path = url[len(prefix):].split('/', 3)
            url = f'https://cdn.jsdmirror.com/gh/{owner}/{repository}@{branch}/{path}'
        rows.append({**item, 'url': url})
    return rows


def main():
    policy = read('config/policy.json')
    categories = read('config/categories.json')
    overrides = read('config/site-overrides.json')
    base = f'https://raw.githubusercontent.com/{policy["repository"]}/{policy["branch"]}'
    records = read('data/records.json')
    statuses = {normalize(item['url']): item for item in read('data/site-status.json')}
    candidates = read('data/venera-candidates.json')
    native_path = ROOT / 'native/naver_webtoon_ko.js'
    candidates.append({'repository': policy['repository'], 'url': base + '/native/naver_webtoon_ko.js', 'sha256': hashlib.sha256(native_path.read_bytes()).hexdigest(), 'native_file': 'native/naver_webtoon_ko.js', 'redistributable': False, 'metadata': {'key': 'naver_webtoon_ko', 'name': 'NAVER WEBTOON 韩文原文', 'version': '1.0.0', 'minAppVersion': '1.6.3', 'homes': ['https://comic.naver.com/']}})
    aliases = policy['aliases']
    priority = policy['preferred_repositories']
    groups = collections.defaultdict(list)
    for item in candidates:
        key = item['metadata']['key']
        groups[aliases.get(key, key)].append(item)
    selected = []
    conflicts = []
    for site_key, items in sorted(groups.items()):
        chosen = min(items, key=lambda item: (priority.index(item['repository']) if item['repository'] in priority else 99, item['metadata']['key'] != site_key, item['url']))
        selected.append((site_key, chosen))
        if len(items) > 1:
            conflicts.append({'site_key': site_key, 'selected_key': chosen['metadata']['key'], 'selected_url': chosen['url'], 'selection': 'configured-repository-priority; never compare different authors versions', 'alternatives': [{'key': item['metadata']['key'], 'repository': item['repository'], 'url': item['url'], 'sha256': item['sha256']} for item in items]})
    write('catalog/venera-alternatives.json', conflicts)
    catalog = []
    indexes = {key: [] for key in categories}
    for site_key, item in selected:
        metadata = item['metadata']
        override = overrides.get(site_key, {})
        home = override.get('home') or next(iter(metadata.get('homes') or []), '')
        matching = [record for record in records if record['ecosystem'] == 'Venera' and record['repository'] == item['repository'] and record['identifier'] == metadata['key']]
        previous = matching[0] if matching else {}
        if not home and previous.get('url_evidence') not in ('candidate-extracted-from-script-needs-review',):
            home = previous.get('home_url', '')
        home = normalize(home)
        status = statuses.get(home, {}).get('status', 'unverified')
        languages = override.get('languages') or previous.get('languages', [])
        language_evidence = 'manual-source-review' if override.get('languages') else 'upstream-metadata'
        if not languages and re.search(r'[\u4e00-\u9fff]', metadata['name']) and site_key not in GALLERIES:
            languages = ['zh']
            language_evidence = 'name-inference-candidate; not-site-verification'
        rating = override.get('rating', 'unknown')
        media = override.get('media', 'gallery' if site_key in GALLERIES else 'manga')
        if site_key in GALLERIES:
            rating = 'adult' if site_key in ('cosplayrule34', 'everiaclub') else 'unknown'
        region = override.get('region', 'unknown')
        tags = tags_for(languages, rating, region, media, status)
        if item.get('native_file'):
            path = ROOT / 'venera/scripts' / (metadata['key'] + '.js')
            path.parent.mkdir(parents=True, exist_ok=True)
            text = (ROOT / item['native_file']).read_text(encoding='utf-8')
            path.write_text(text, encoding='utf-8', newline='\n')
            url = base + '/venera/scripts/' + metadata['key'] + '.js'
            distribution = 'native-project-implementation'
            published_hash = hashlib.sha256(text.encode()).hexdigest()
        elif item['redistributable']:
            text = (ROOT / item['local_file']).read_text(encoding='utf-8-sig')
            job_path = ROOT / '.cache/vendor-inspect.json'
            job_path.parent.mkdir(exist_ok=True)
            normalized_path = ROOT / '.cache/vendor-normalized.js'
            normalized_path.write_text(text, encoding='utf-8', newline='\n')
            job_path.write_text(json.dumps([{'path': str(normalized_path)}]), encoding='utf-8')
            inspected = subprocess.run(['node', 'tools/inspect.mjs', str(job_path)], cwd=ROOT, capture_output=True, check=True)
            parsed = json.loads(inspected.stdout)[0]
            if parsed.get('error'):
                raise ValueError(parsed['error'])
            new_url = base + '/venera/scripts/' + metadata['key'] + '.js'
            insertion = '\n    url = ' + json.dumps(new_url) + ';\n'
            text = text[:parsed['metadata']['classEnd']] + insertion + text[parsed['metadata']['classEnd']:]
            path = ROOT / 'venera/scripts' / (metadata['key'] + '.js')
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding='utf-8', newline='\n')
            url = new_url
            distribution = 'local-apache-adaptation; update-url-only'
            published_hash = hashlib.sha256(text.encode()).hexdigest()
        else:
            url = item.get('download_url', item['url'])
            distribution = 'upstream-link; no-third-party-code-republication'
            published_hash = item['sha256']
        label = ' / '.join(categories[tag] for tag in tags if tag not in ('all', 'attention'))
        entry = {'name': metadata['name'], 'key': metadata['key'], 'version': metadata['version'], 'fileName': metadata['key'] + '.js', 'url': url, 'description': label + '；来源 ' + item['repository'] + '；阅读未验收'}
        if metadata.get('minAppVersion'):
            entry['minAppVersion'] = metadata['minAppVersion']
        for tag in tags:
            indexes[tag].append(entry)
        catalog.append({'site_key': site_key, 'key': metadata['key'], 'name': metadata['name'], 'home_url': home, 'languages': languages, 'language_evidence': language_evidence, 'region': region, 'content_rating': rating, 'media': media, 'translation_status': override.get('translation', 'unknown'), 'categories': tags, 'homepage_status': status, 'homepage_check': statuses.get(home), 'reading_status': 'unverified', 'repository': item['repository'], 'upstream_url': item['url'], 'upstream_sha256': item['sha256'], 'published_url': url, 'published_sha256': published_hash, 'distribution': distribution, 'classification_evidence': override.get('evidence', 'upstream metadata; unknown fields retained')})
    for category, index in indexes.items():
        write(f'venera/{category}/index.json', index)
        write(f'venera/{category}/mirror.json', mirror_index(index))
    write('venera/index.json', indexes['all'])
    write('venera/mirror.json', mirror_index(indexes['all']))
    write('index.json', indexes['all'])
    write('catalog/venera.json', catalog)
    csv_file('catalog/venera.csv', catalog, ['site_key', 'key', 'name', 'home_url', 'languages', 'region', 'content_rating', 'media', 'categories', 'homepage_status', 'reading_status', 'repository', 'upstream_url', 'distribution', 'classification_evidence'])
    cimoc = read('upstream/cimoc/' + policy['cimoc']['baseline'] + '.json')
    if not isinstance(cimoc, dict) or len(cimoc) < 100 or not all(key in cimoc for key in ('BAOZIMH', 'COPYMH', 'TENCENT')):
        raise ValueError('Cimoc baseline schema failure')
    source_base = {key: value for key, value in cimoc.items()}
    source_base['backup_update'] = base + '/cimoc/sourceBaseUrl.json'
    source_base['update_backup_my'] = f'https://cdn.jsdmirror.com/gh/{policy["repository"]}@{policy["branch"]}/cimoc/sourceBaseUrl.json'
    write('sourceBaseUrl.json', source_base)
    write('cimoc/sourceBaseUrl.json', source_base)
    write('cimoc/upstream-original.json', cimoc)
    cimoc_catalog = []
    cimoc_overrides = read('config/cimoc-classification.json')
    for key, value in cimoc.items():
        home = normalize(value.get('baseUrl', '') if isinstance(value, dict) else value if isinstance(value, str) else '')
        health = statuses.get(home, {})
        rating = 'adult' if key in ('EHENTAI', 'JMTT', 'BASEURLHLV2', 'BASEURLJMV2', 'WNACG', 'JOYHENTAI', 'HHAAZZ', 'HHAAZZ_SW') else 'unknown'
        role = 'source-or-parser-config' if isinstance(value, dict) else 'url-or-server-or-alias' if home else 'global-or-non-url-config'
        classification = cimoc_overrides.get(key, {})
        languages = classification.get('languages', [])
        region = classification.get('region', 'unknown')
        rating = classification.get('rating', rating)
        status = health.get('status', 'unverified')
        cimoc_catalog.append({'key': key, 'role': role, 'home_url': home, 'homepage_status': status, 'content_rating': rating, 'languages': languages, 'region': region, 'categories': tags_for(languages, rating, region, 'manga', status), 'classification_evidence': classification.get('evidence', '未确认站点地区及语言，保留未知'), 'has_selectors': isinstance(value, dict) and bool(value.get('searchInfoList')), 'reading_status': 'unverified', 'upstream': policy['cimoc']['feeds'][policy['cimoc']['baseline']]})
    write('catalog/cimoc.json', cimoc_catalog)
    csv_file('catalog/cimoc.csv', cimoc_catalog, ['key', 'role', 'home_url', 'languages', 'region', 'categories', 'homepage_status', 'content_rating', 'classification_evidence', 'has_selectors', 'reading_status', 'upstream'])
    for category in categories:
        write(f'catalog/cimoc-categories/{category}.json', [row for row in cimoc_catalog if category in row['categories']])
    raw_records = []
    for record in records:
        if record['ecosystem'] == 'XCimoc':
            continue
        record = {**record}
        home = normalize(record.get('home_url', ''))
        status = statuses.get(home, {}).get('status', 'unverified')
        record['homepage_status'] = status
        record['reading_status'] = 'unverified'
        record['categories'] = tags_for(record.get('languages', []), record.get('content_rating', 'unknown'), record.get('region', 'unknown'), 'unknown', status)
        record['conversion_status'] = 'native-or-existing-implementation' if record['ecosystem'] in ('Venera', 'Cimoc-config') else 'reference-only; not-compatible-with-target-clients'
        raw_records.append(record)
    write('catalog/all-sources.json', raw_records)
    csv_file('catalog/all-sources.csv', raw_records, ['local_record_id', 'name', 'ecosystem', 'repository', 'identifier', 'home_url', 'languages', 'content_rating', 'categories', 'homepage_status', 'conversion_status'])
    grouped = collections.defaultdict(list)
    for record in raw_records:
        url = normalize(record.get('home_url', ''))
        if url:
            grouped[url].append(record['local_record_id'])
    write('catalog/endpoint-groups.json', [{'url': url, 'records': ids} for url, ids in sorted(grouped.items())])
    stats = {'venera_sources': len(catalog), 'venera_vendored_apache': sum(item['distribution'].startswith('local-') for item in catalog), 'venera_native': sum(item['distribution'].startswith('native-') for item in catalog), 'venera_upstream_links': sum(item['distribution'].startswith('upstream-') for item in catalog), 'venera_categories': {key: len(index) for key, index in indexes.items()}, 'cimoc_configuration_items': len(cimoc), 'catalog_records': len(raw_records), 'unique_exact_urls': len(grouped), 'reading_runtime_verified': False, 'regions_independently_verified': False, 'targets': ['Venera', 'Cimoc Android']}
    write('catalog/summary.json', stats)
    create_docs(policy, categories, stats, catalog)
    print(json.dumps(stats, ensure_ascii=False))


def create_docs(policy, categories, stats, catalog):
    repo = policy['repository']
    raw = f'https://raw.githubusercontent.com/{repo}/main'
    mirror = f'https://cdn.jsdmirror.com/gh/{repo}@main'
    lines = ['# Venera / Cimoc 自用图源聚合', '', '跨仓库去重、分类和访问检查；目标为 Venera 与原版 Cimoc Android。当前提供可在线获取的客户端格式，阅读链路尚未在实际 APK 验收。', '', '## 直接导入', '', '| 客户端 | GitHub 原始入口 | 国内网络候选镜像 |', '| --- | --- | --- |', f'| Venera 总索引 | [{raw}/venera/index.json]({raw}/venera/index.json) | [{mirror}/venera/index.json]({mirror}/venera/index.json) |', f'| 原版 Cimoc Android | [{raw}/cimoc/sourceBaseUrl.json]({raw}/cimoc/sourceBaseUrl.json) | [{mirror}/cimoc/sourceBaseUrl.json]({mirror}/cimoc/sourceBaseUrl.json) |', '', 'Venera：漫画源 → 漫画源列表／源仓库 → 填入索引 URL → 刷新并安装。原版旧 Venera 只保存一个列表地址；支持多个仓库的衍生版本可分别添加分类索引。客户端版本须满足每个条目的 minAppVersion。', '', 'Cimoc：源更新／导入入口粘贴完整 sourceBaseUrl.json URL，使用你提供下载渠道的 Android 版。不同版本界面名称可能不同。该文件保持原有配置 key 和值类型；它更新既有解析器配置，不能凭空安装 Kotlin/APK/WASM/JS 解析器。', '', '镜像属于第三方服务，提供的是订阅文件访问路径，不代表漫画网站在国内可读。请以 docs/distribution-check.json 的逐入口结果和时间为准。', '', '## Venera 分类索引', '', '| 分类 | 条目数 | 原始入口 | 镜像入口 |', '| --- | ---: | --- | --- |']
    for key, title in categories.items():
        lines.append(f'| {title} | {stats["venera_categories"][key]} | [导入]({raw}/venera/{key}/index.json) | [镜像]({mirror}/venera/{key}/index.json) |')
    lines.extend(['', '分类可交叉：中文语言不代表中国大陆站点；日文／韩文标签仅为原文候选，不按站名断定生肉。没有确认分级的保留未知，不能当全年龄。空分类表示尚无可发布的目标客户端实现，其他生态参考项仍保留在完整目录。', '', 'Cimoc 使用完整配置；[Cimoc 分类表](catalog/cimoc.csv)用于查看 key、角色、分级和访问状态，不将服务器、兼容别名、开关误算成独立图源。', '', '## 当前覆盖与状态', '', f'- Venera：{stats["venera_sources"]} 个去重后的实现；{stats["venera_vendored_apache"]} 个 Apache-2.0 转换源随仓库提供，{stats["venera_upstream_links"]} 个通过上游脚本 URL 导入。', f'- Cimoc：{stats["cimoc_configuration_items"]} 项兼容配置。基线为 miuscapp 公开配置；保留原站点地址，仅将两个更新回退字段指回本仓库。', f'- 跨生态参考目录：{stats["catalog_records"]} 条记录；格式不兼容的条目标记 reference-only，不混入客户端索引。', '- 访问成功只证明当时取得响应；搜索、详情、章节、图片和实际宿主阅读分别验收。当前 read-verified 数量为 0。', '- 失败源保留原因及镜像/HTTPS修复线索，不根据一次失败直接删除，也不把未经解析验证的替代域名写进 Cimoc。', '', '## 列表、分类与修复', '', '- [Venera 分类目录](catalog/venera.csv)、[完整 JSON](catalog/venera.json)', '- [同站/同 key 备选及选择记录](catalog/venera-alternatives.json)', '- [所有生态候选分类](catalog/all-sources.csv)、[完整 JSON](catalog/all-sources.json)', '- [精确 URL 分组](catalog/endpoint-groups.json)', '- [Cimoc 配置分类](catalog/cimoc.csv)、[上游原配置](cimoc/upstream-original.json)', '- [失败项与修复证据](data/repair-evidence.json)', '- [参考仓库与许可说明](REFERENCES.md)', '- [转换与验收边界](docs/COMPATIBILITY.md)', '', '## 自动更新', '', 'GitHub Actions 每日获取配置内上游索引和脚本，验证语法与格式，重新去重分类并生成导入文件；生成或验证失败则不提交，现有发布文件保留。手动运行 workflow_dispatch 可立即刷新。首次推送后的 Actions 状态应在仓库 Actions 页面查看。', '', '本地使用 Python 3.11+ 与 Node 20+：npm ci，然后 python tools/refresh.py，再 npm run build、npm run validate、npm test。站点访问抽测独立于脚本分发测试；data/site-status.json 每条带时间与路由。新源无访问证据时标未验证。', '', '## 归属', '', '感谢参考仓库的作者和贡献者。自有工具遵循根 LICENSE；upstream/venera 与 venera/scripts 的 20 个转换源遵循 Apache-2.0，保留 SPDX 与上游 URL，见 licenses/Apache-2.0.txt、THIRD_PARTY_NOTICES.md。未检测到明确再分发许可的脚本只引用上游地址。漫画内容权利与图源代码许可分别处理。', ''])
    lines = [line.replace(f'{stats["venera_vendored_apache"]} 个 Apache-2.0 转换源随仓库提供，', f'{stats["venera_native"]} 个本项目新增源、{stats["venera_vendored_apache"]} 个 Apache-2.0 转换源随仓库提供，').replace('当前 read-verified 数量为 0。', '当前实际 APK read-verified 数量为 0；适配环境的搜索到图片抽测见 [运行记录](docs/runtime-smoke.json)。') for line in lines]
    lines = [re.sub(re.escape(mirror) + r'/venera/([^\s\])]*?)index\.json', lambda match: mirror + '/venera/' + match[1] + 'mirror.json', line) for line in lines]
    lines.extend(['', '镜像索引的安装链接同步改写为镜像路径；上游脚本内部的自更新地址仍可能使用 GitHub，需要可访问的网络。', '', '每日北京时间 10:17 触发任务，还检查已发布 Venera/Cimoc 的已知主页，记录在 [最新主页检查](docs/last-health.json)。分类反映最近检查主机的结果；Actions 没有代理时，代理分类可能为空。本地可运行 python tools/health.py 后重新 build。Cimoc 的分类 JSON 位于 catalog/cimoc-categories，仅供查看，导入始终使用完整配置。', '', '可直接打开 [修复记录](docs/REPAIRS.md)、[仓库 Actions](https://github.com/' + repo + '/actions) 和 [公共分发检查](docs/distribution-check.json)。', ''])
    (ROOT / 'README.md').write_text('\n'.join(lines), encoding='utf-8')
    refs = ['# 参考仓库', '', '以下保留来源，不将跨生态源码当成已转换可用源。星数和更新时间为 2026-12-09 调研快照；最新运行状态另看 Actions。', '', '| 仓库 | 生态 | 星数快照 | 用途 |', '| --- | --- | ---: | --- |']
    for item in read('data/repositories.json'):
        if 'xcimoc' in item['repository'].lower():
            continue
        refs.append(f'| [{item["repository"]}]({item["url"]}) | {item["ecosystem"]} | {item["stars"]} | {item.get("notes", "")} |')
    refs.extend(['', 'Venera 的脚本分发来自 data/venera-candidates.json，记录 SHA-256、索引 URL、实际 key 和版本；catalog/venera-alternatives.json 保留被选项及备选。', '', 'Cimoc 配置参考：', ''])
    refs.extend(['', '每个仓库的最近推送、归档状态、许可、分支与覆盖语言见 [研究数据](data/repositories.json)；星数仅用于发现优先级，不等于图源可用性。分发清单访问证据见 [feed-research.json](data/feed-research.json)。', ''])
    refs.extend(f'- [{name}]({url})' for name, url in policy['cimoc']['feeds'].items())
    refs.extend(['', 'Keiyoushi → Venera 的 20 个已有移植来自 handahao666-boop/venera_comic_source，固定的原始 Kotlin 提交已保留在脚本首部。项目仅修改已分发脚本的自身更新 URL，使后续更新留在本仓库；原始快照保存于 upstream/venera。其余跨格式转换仍按站点和宿主接口逐个实现，未完成的不宣称可用。', ''])
    (ROOT / 'REFERENCES.md').write_text('\n'.join(refs), encoding='utf-8')
    notices = ['# Third-party notices', '', 'Root LICENSE applies to original project tooling, not to third-party source files.', '', 'The following files are adapted from handahao666-boop/venera_comic_source under Apache-2.0, based on Keiyoushi contributors. Copyright and source notices remain in each script. See licenses/Apache-2.0.txt.', '', 'Changes: appended a Venera source update URL pointing at this repository; site parsing logic is unchanged.', '']
    for item in catalog:
        if item['distribution'].startswith('local-'):
            notices.append(f'- venera/scripts/{item["key"]}.js — {item["upstream_url"]} — original SHA-256 {item["upstream_sha256"]}')
    (ROOT / 'THIRD_PARTY_NOTICES.md').write_text('\n'.join(notices) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
