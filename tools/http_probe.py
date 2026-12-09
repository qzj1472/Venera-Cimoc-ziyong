import hashlib
import json
import sys
import urllib.parse
import urllib.request


def main():
    job = json.load(sys.stdin)
    parsed = urllib.parse.urlsplit(job['url'])
    if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError('Expected public HTTPS URL')
    headers = {'User-Agent': 'Mozilla/5.0 SourceCompatibilityProbe/1.0', **job.get('headers', {})}
    request = urllib.request.Request(job['url'], headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        body = response.read(12_000_001)
        if len(body) > 12_000_000:
            raise ValueError('Response exceeds probe limit')
        result = {'status': response.status, 'url': response.url, 'contentType': response.headers.get('Content-Type', ''), 'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest()}
        if job.get('image'):
            signature = body.startswith(b'\xff\xd8\xff') or body.startswith(b'\x89PNG\r\n\x1a\n') or body.startswith((b'GIF87a', b'GIF89a')) or (body[:4] == b'RIFF' and body[8:12] == b'WEBP')
            result['imageSignature'] = signature
        else:
            result['body'] = body.decode('utf-8-sig')
        print(json.dumps(result))


if __name__ == '__main__':
    main()
