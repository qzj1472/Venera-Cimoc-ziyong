import concurrent.futures
import datetime
import hashlib
import json
from pathlib import Path
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/'
MIRROR = 'https://cdn.jsdmirror.com/gh/qzj1472/Venera-Cimoc-ziyong@main/'


def check(job):
    url, path, route = job
    result = {'url': url, 'path': path, 'route': route, 'checked_at': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({})) if route == 'direct' else urllib.request.build_opener()
        with opener.open(urllib.request.Request(url, headers={'User-Agent': 'SourceSubscriptionVerification/1.0', 'Cache-Control': 'no-cache'}), timeout=20) as response:
            body = response.read(8_000_001)
            if len(body) > 8_000_000:
                raise ValueError('Size limit exceeded')
            local = (ROOT / path).read_bytes()
            if path.endswith('.json'):
                matches = json.loads(body) == json.loads(local)
            else:
                matches = body.decode('utf-8-sig').replace('\r\n', '\n') == local.decode('utf-8-sig').replace('\r\n', '\n')
            result.update(status='passed' if matches else 'content-mismatch', http_status=response.status, final_url=response.url, sha256=hashlib.sha256(body).hexdigest(), bytes=len(body), matches_local=matches)
    except Exception as error:
        result.update(status='failed', error=str(error))
    return result


def main():
    paths = ['venera/index.json', 'venera/mirror.json', 'cimoc/sourceBaseUrl.json']
    paths += ['venera/scripts/' + key + '.js' for key in ('xkcd', 'terrahistoricus', 'naver_webtoon_ko')]
    jobs = [(base + path, path, route) for base in (BASE, MIRROR) for path in paths for route in ('direct', 'system-proxy')]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(check, jobs))
    report = {'scope': 'public subscription documents and three runtime-tested scripts; direct and configured system proxy, geography unverified', 'checked_at': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'passed': sum(row['status'] == 'passed' for row in results), 'total': len(results), 'results': results}
    (ROOT / 'docs/distribution-check.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Distribution checks:', report['passed'], '/', report['total'])


if __name__ == '__main__':
    main()
