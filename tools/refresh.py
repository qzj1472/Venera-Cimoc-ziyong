import concurrent.futures
import datetime
import hashlib
import json
import re
from pathlib import Path
import subprocess
import urllib.parse
import urllib.request


ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def save(path, value):
    file = ROOT / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def download(url):
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError('Invalid distribution URL')
    request = urllib.request.Request(url, headers={'User-Agent': 'Venera-Cimoc-Source-Aggregator/1.0'})
    with urllib.request.urlopen(request, timeout=25) as response:
        if response.status != 200:
            raise ValueError('HTTP ' + str(response.status))
        body = response.read(8_000_001)
        if len(body) > 8_000_000:
            raise ValueError('Distribution response exceeds size limit')
        return body


def download_script(item):
    try:
        return download(item['url']), item['url']
    except Exception:
        parsed = urllib.parse.urlsplit(item['url'])
        match = re.fullmatch(r'/gh/([^/]+/[^/@]+)@([^/]+)/(.*)', parsed.path)
        if parsed.hostname != 'cdn.jsdmirror.com' or not match:
            raise
        fallback = 'https://raw.githubusercontent.com/' + '/'.join(match.groups())
        return download(fallback), fallback


def main():
    policy = load('config/policy.json')
    current = load('data/venera-candidates.json')
    feeds = {item['repository'] for item in current}
    feed_urls = {repo: 'https://cdn.jsdmirror.com/gh/' + repo + '@main/index.json' for repo in feeds}
    feed_urls['laincat/vensrc'] = 'https://github.com/laincat/vensrc/releases/latest/download/index.json'
    jobs = []
    fetches = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        futures = {pool.submit(download, url): (repo, url) for repo, url in feed_urls.items()}
        for future in concurrent.futures.as_completed(futures):
            repo, url = futures[future]
            try:
                entries = json.loads(future.result())
                if not isinstance(entries, list) or not entries:
                    raise ValueError('Expected nonempty Venera index array')
                for index, entry in enumerate(entries):
                    target = urllib.parse.urljoin(url, entry.get('url') or entry.get('fileName', ''))
                    if not urllib.parse.urlsplit(target).path.endswith('.js'):
                        continue
                    jobs.append({'repository': repo, 'url': target, 'index_name': entry.get('name', ''), 'index_key': entry.get('key', '')})
                fetches.append({'repository': repo, 'url': url, 'status': 'fetched'})
            except Exception as error:
                fetches.append({'repository': repo, 'url': url, 'status': 'failed-retain-previous', 'error': str(error)})
    jobs = list({(item['repository'], item['url']): item for item in jobs}.values())
    inspected_jobs = []
    failed = []
    folder = ROOT / '.cache/refresh'
    folder.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(download_script, item): item for item in jobs}
        for future in concurrent.futures.as_completed(futures):
            item = futures[future]
            try:
                body, download_url = future.result()
                text = body.decode('utf-8-sig')
                path = folder / (hashlib.sha256(item['url'].encode()).hexdigest() + '.js')
                path.write_bytes(body)
                inspected_jobs.append({**item, 'download_url': download_url, 'path': str(path), 'sha256': hashlib.sha256(body).hexdigest()})
            except Exception as error:
                failed.append({**item, 'error': str(error)})
    save('.cache/refresh-jobs.json', inspected_jobs)
    result = subprocess.run(['node', 'tools/inspect.mjs', '.cache/refresh-jobs.json'], cwd=ROOT, capture_output=True, check=True)
    new = []
    for item in json.loads(result.stdout):
        if item.get('error'):
            failed.append({'url': item['url'], 'repository': item['repository'], 'error': item['error']})
            continue
        metadata = item['metadata']
        filename = urllib.parse.urlsplit(item['url']).path.rsplit('/', 1)[-1]
        text = Path(item['path']).read_text(encoding='utf-8')
        redistributable = item['repository'] == 'handahao666-boop/venera_comic_source' and filename in policy['apache_files'] and 'SPDX-License-Identifier: Apache-2.0' in text
        row = {'repository': item['repository'], 'url': item['url'], 'download_url': item.get('download_url', item['url']), 'sha256': item['sha256'], 'metadata': {key: metadata.get(key) for key in ('className', 'name', 'key', 'version', 'minAppVersion', 'url', 'homes')}, 'redistributable': redistributable}
        if redistributable:
            row['local_file'] = 'upstream/venera/' + filename
            (ROOT / row['local_file']).write_bytes(Path(item['path']).read_bytes())
        new.append(row)
    if not new:
        raise RuntimeError('No valid refreshed scripts; previous snapshot retained')
    refreshed = {(item['repository'], item['url']): item for item in new}
    for item in current:
        refreshed.setdefault((item['repository'], item['url']), item)
    save('data/venera-candidates.json', sorted(refreshed.values(), key=lambda item: (item['repository'], item['url'])))
    cimoc_fetches = []
    for feed, url in policy['cimoc']['feeds'].items():
        try:
            data = json.loads(download(url))
            if not isinstance(data, dict) or len(data) < 100 or not all(key in data for key in ('BAOZIMH', 'COPYMH', 'TENCENT')):
                raise ValueError('Cimoc configuration contract rejected')
            baseline = load('upstream/cimoc/' + feed + '.json')
            for key, value in baseline.items():
                if key not in data or type(data[key]) is not type(value):
                    raise ValueError('Cimoc key/type changed: ' + key)
            save('upstream/cimoc/' + feed + '.json', data)
            cimoc_fetches.append({'feed': feed, 'url': url, 'status': 'fetched', 'sha256': hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()})
        except Exception as error:
            cimoc_fetches.append({'feed': feed, 'url': url, 'status': 'failed-retain-previous', 'error': str(error)})
    save('docs/last-refresh.json', {'checked_at': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'feeds': sorted(fetches, key=lambda item: item['repository']), 'scripts_refreshed': len(new), 'script_failures': failed, 'cimoc': cimoc_fetches, 'reading_verified': False})
    print('Refreshed scripts:', len(new), 'retained candidates:', len(refreshed), 'failed jobs:', len(failed))


if __name__ == '__main__':
    main()
