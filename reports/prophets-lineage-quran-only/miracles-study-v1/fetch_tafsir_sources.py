"""Archive new tafsir reference pages separately; never refresh over old bytes."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
import hashlib
import json
import urllib.request

HERE = Path(__file__).resolve().parent
SAVED = HERE / 'tafsir-sources-2026-12-14'
BOOKS = {
    'saadi': '2:31 2:260 11:40 54:13 11:58 7:73 21:69 37:107 11:71 54:37 11:82 12:96 12:94 12:37 12:49 11:94 21:84 38:42 19:57 20:20 20:22 7:130 7:133 7:134 26:63 2:60 2:56 2:73 7:171 7:143 2:57 10:89 28:81 18:61 34:10 21:79 27:16 27:19 27:22 21:81 34:12 38:37 27:40 34:14 38:34 38:33 37:145 37:146 10:98 3:40 3:41 19:10 19:12 3:47 19:30 3:49 5:110 5:115 4:158 17:88 17:1 53:18 54:1 30:4 48:27 54:45 3:125 8:17 8:43 9:40 66:3 72:1 28:13 26:189 46:25 5:67 11:36',
    'katheer': '2:260 19:57 17:101 7:133 5:115 27:40 54:1 12:37 38:33 38:34 21:84 3:49 17:1 2:31 7:73 21:69 12:96 20:20 26:63 34:10 27:16 34:12 37:145 19:10 19:30 4:158 17:88 53:18',
    'tabary': '5:115 17:101 2:260',
}


class TafsirText(HTMLParser):
    def __init__(self, book):
        super().__init__(convert_charrefs=True)
        self.target = 'div_' + book
        self.depth = 0
        self.after_separator = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if not self.depth:
            if dict(attrs).get('id') == self.target:
                self.depth = 1
            return
        if tag == 'hr':
            self.after_separator = True
        if tag in {'p', 'div', 'br', 'hr'}:
            self.parts.append('\n')
        if tag not in {'br', 'hr', 'img', 'input', 'meta', 'link', 'wbr', 'source', 'area'}:
            self.depth += 1

    def handle_endtag(self, tag):
        if self.depth and tag not in {'br', 'hr', 'img', 'input', 'meta', 'link', 'wbr', 'source', 'area'}:
            self.depth -= 1
            if tag in {'p', 'div'}:
                self.parts.append('\n')

    def handle_data(self, data):
        if self.depth and self.after_separator:
            self.parts.append(data)


def fetch(book, ref):
    s, a = ref.split(':')
    key = f'{book}-{s}-{a}'
    url = f'https://quran.ksu.edu.sa/tafseer/{book}/sura{s}-aya{a}.html'
    path = SAVED / (key + '.html')
    if path.exists():
        raw = path.read_bytes()
        origin = 'existing_archive_not_replaced'
    else:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=25) as response:
            raw = response.read()
        with path.open('xb') as handle:
            handle.write(raw)
        origin = 'new_download'
    parser = TafsirText(book)
    parser.feed(raw.decode('utf-8', errors='strict'))
    text = '\n'.join(line.strip() for line in ''.join(parser.parts).splitlines() if line.strip())
    assert len(text) > 10, f'Empty tafsir extraction: {url}'
    return {'id': key, 'book': book, 'reference': ref, 'url': url,
            'archive': str(path.relative_to(HERE)).replace('\\', '/'),
            'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw),
            'retrieved_utc': datetime.now(timezone.utc).isoformat(),
            'origin': origin, 'explanation_text_for_review': text,
            'use': 'شرح المعنى فقط؛ ليس مصدر اقتباس النص القرآني ولا لإضافة معجزة لم ترد في القرآن.'}


def main():
    SAVED.mkdir(parents=True, exist_ok=True)
    jobs = [(b, r) for b, refs in BOOKS.items() for r in refs.split()]
    results, errors = [], []
    with ThreadPoolExecutor(max_workers=8) as pool:
        pending = {pool.submit(fetch, b, r): (b, r) for b, r in jobs}
        for future in as_completed(pending):
            b, r = pending[future]
            try:
                row = future.result()
                results.append(row)
            except Exception as exc:
                errors.append({'book': b, 'reference': r, 'error': str(exc)})
    results.sort(key=lambda r: (r['book'], tuple(map(int, r['reference'].split(':')))))
    path = HERE / 'tafsir-readings.json'
    path.write_text(json.dumps({'scope': 'مراجع شرح منفصلة عن أصل القرآن؛ نصوص التفاسير ليست نصوصًا قرآنية مرجعية.',
                               'sources': results, 'errors': errors}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'saved': len(results), 'errors': errors}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
