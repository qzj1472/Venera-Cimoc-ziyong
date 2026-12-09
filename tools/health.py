import concurrent.futures
import datetime
import json
from pathlib import Path
import re
import urllib.error
import urllib.request


ROOT = Path(__file__).resolve().parents[1]


def check(url):
    routes = [('direct', urllib.request.build_opener(urllib.request.ProxyHandler({})))]
    if urllib.request.getproxies():
        routes.append(('system-proxy', urllib.request.build_opener()))
    attempts = []
    result = {'url': url, 'checked_at': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'geography': 'execution-host; country-not-independently-verified'}
    for route, opener in routes:
        try:
            request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 SourceHealthCheck/1.0'})
            with opener.open(request, timeout=12) as response:
                sample = response.read(180000).decode('utf-8', errors='replace')
                title = re.search(r'<title[^>]*>(.*?)</title>', sample, re.I | re.S)
                status = 'direct-http-reachable' if route == 'direct' else 'proxy-http-reachable'
                if any(value in sample.lower() for value in ('cf-chl-', 'just a moment...', 'checking your browser', 'captcha-container')):
                    status = 'needs-browser-verification'
                result.update(status=status, http_status=response.status, final_url=response.url, route=route, title=re.sub(r'\s+', ' ', title.group(1)).strip()[:200] if title else '', error='')
                attempts.append({'route': route, 'status': status, 'http_status': response.status})
                if status in ('direct-http-reachable', 'proxy-http-reachable'):
                    break
        except urllib.error.HTTPError as error:
            result.update(status='not-found' if error.code == 404 else 'needs-login' if error.code == 401 else 'http-error', http_status=error.code, route=route, final_url=error.url, error=str(error))
            attempts.append({'route': route, 'http_status': error.code, 'error': str(error)})
        except Exception as error:
            result.update(status='network-error', http_status=None, route=route, final_url=url, error=str(error))
            attempts.append({'route': route, 'error': str(error)})
    result['attempts'] = attempts
    return result


def main():
    catalog = json.loads((ROOT / 'catalog/venera.json').read_text(encoding='utf-8')) + json.loads((ROOT / 'catalog/cimoc.json').read_text(encoding='utf-8'))
    urls = sorted({row['home_url'] for row in catalog if row['home_url'].startswith(('https://', 'http://'))})
    previous = json.loads((ROOT / 'data/site-status.json').read_text(encoding='utf-8'))
    records = {row['url']: row for row in previous}
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(check, urls))
    records.update({row['url']: row for row in results})
    (ROOT / 'data/site-status.json').write_text(json.dumps(list(records.values()), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    report = {'scope': 'published Venera and original Cimoc home URLs; HTTP only, no parser or regional verification', 'checked_at': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'checked': len(results), 'reachable': sum(row['status'] in ('direct-http-reachable', 'proxy-http-reachable') for row in results), 'results': results}
    (ROOT / 'docs/last-health.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Checked homes:', report['checked'], 'HTTP reachable:', report['reachable'])


if __name__ == '__main__':
    main()
