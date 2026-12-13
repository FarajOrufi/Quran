"""Acquire original Quran resources over HTTPS, without editing their bytes."""
from pathlib import Path
import concurrent.futures
import datetime
import hashlib
import json
import urllib.request
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'sources'
OUT.mkdir(exist_ok=True)
PARAMS = dict(quranType='uthmani', marks='true', sajdah='true', rub='true', tatweel='true', agree='true')
BASE = 'https://tanzil.net/pub/download/index.php?'
JOBS = [
    ('kfgqpc/1441-mushaf-hafs-ai.zip', 'https://qurancomplex.gov.sa/files/downloads/1441-mushaf-hafs-ai.zip'),
    ('kfgqpc/mushaf-printing.html', 'https://qurancomplex.gov.sa/mushaf-printing'),
    ('tanzil/quran-uthmani-numbered.txt', BASE + urlencode(dict(PARAMS, outType='txt-2'))),
    ('tanzil/quran-uthmani.xml', BASE + urlencode(dict(PARAMS, outType='xml'))),
    ('tanzil/quran-uthmani-plain.txt', BASE + urlencode(dict(PARAMS, outType='txt'))),
    ('tanzil/quran-data.xml', 'https://tanzil.net/res/text/metadata/quran-data.xml'),
    ('tanzil/download.html', 'https://tanzil.net/pub/download/index.php'),
    ('tanzil/license.html', 'https://tanzil.net/docs/Text_License'),
    ('tanzil/project-verification.html', 'https://tanzil.net/docs/Tanzil_Project'),
    ('tanzil/medina-mushaf.html', 'https://tanzil.net/docs/Medina_Mushaf'),
    ('tanzil/text-types.html', 'https://tanzil.net/docs/Quran_Text_Types'),
    ('tanzil/updates.html', 'https://tanzil.net/updates/'),
]

def acquire(job):
    name, url = job
    dest = OUT / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + '.part')
    h = hashlib.sha256()
    size = 0
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    req = urllib.request.Request(url, headers={'User-Agent': 'QuranLocalIntegrityReview/1.0'})
    with urllib.request.urlopen(req, timeout=60) as response, tmp.open('wb') as f:
        headers = {k.lower(): v for k, v in response.headers.items()}
        final_url = response.url
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            f.write(chunk)
            h.update(chunk)
            size += len(chunk)
            if size % (32 * 1024 * 1024) == 0:
                print(f'{name}: {size // (1024*1024)} MiB', flush=True)
    if 'content-length' in headers:
        assert size == int(headers['content-length']), f'Truncated response: {name}'
    tmp.replace(dest)
    result = dict(path=dest.relative_to(ROOT).as_posix(), requested_url=url,
                  final_url=final_url, downloaded_utc=started, size_bytes=size,
                  sha256=h.hexdigest(), http_headers={k: headers[k] for k in
                  ('content-type', 'content-length', 'etag', 'last-modified') if k in headers})
    print(f'SAVED {name}: {size} bytes; SHA256 {h.hexdigest()}', flush=True)
    return result

if __name__ == '__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(acquire, JOBS))
    (OUT / 'download-manifest.json').write_text(json.dumps(results, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    official = next(r for r in results if r['path'].endswith('.zip'))
    expected = 'c2fa8d93a7c4f689b58eb32756e1ae56cd1b7ce4826f63e09723be8b092224fb'
    assert official['sha256'] == expected, 'Publisher ZIP hash mismatch; do not use!'
    print('PASS: official ZIP SHA-256 matches the publisher fingerprint.', flush=True)
