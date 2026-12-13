"""Validate the distributable website checkout without the large local PDF archives."""
import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from sync_content import APP, ROOT, OUTPUT, derive

ARCHIVES = {
    'sources/kfgqpc/1441-mushaf-hafs-ai.zip',
    'output/pdf/Quran-Hafs-Madinah-604-pages.pdf',
}


def check():
    checked = 0
    for line in (ROOT / 'review/checksums.sha256').read_text(encoding='utf-8').splitlines():
        expected, relative = line.split('  ', 1)
        if relative in ARCHIVES:
            continue
        path = (ROOT / relative).resolve()
        assert path.is_relative_to(ROOT.resolve()) and path.is_file(), relative
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, relative
        checked += 1

    content, source_count = derive()
    assert json.loads(OUTPUT.read_text(encoding='utf-8')) == content, 'Stale UI data'
    assert (APP / 'public/TANZIL-LICENSE.txt').read_text(encoding='utf-8') == content['license']['notice_verbatim']
    for person in content['profiles']:
        sign = person['symbolSign']
        if sign and sign['icon'] in {'ship', 'camel', 'staff', 'metal', 'hoopoe', 'cradle'}:
            asset = APP / 'public/assets' / f"{sign['icon']}.png"
            assert asset.read_bytes().startswith(b'\x89PNG\r\n\x1a\n'), f'Missing PNG: {asset}'

    evidence_file = APP / 'review/browser-validation.json'
    browser_verses = 0
    if evidence_file.exists():
        evidence = json.loads(evidence_file.read_text(encoding='utf-8'))
        verses = {f"{s.attrib['index']}:{a.attrib['index']}": a.attrib['text']
                  for s in ET.parse(ROOT / 'data/quran-hafs-uthmani.xml').getroot() for a in s}
        expected_symbols = sum(bool(person['symbolSign']) for person in content['profiles'])
        for mode in ('desktop', 'mobile'):
            records = evidence[mode]['symbols']
            assert len(records) == expected_symbols
            for record in records:
                assert record['correctTitle'] and record['positionPreserved'] and not record['closed']['open'], record['id']
                assert record['quotes'], record['id']
                for quote in record['quotes']:
                    assert hashlib.sha256(verses[quote['ref']].encode('utf-8')).hexdigest() == quote['sha256']
                    browser_verses += 1
        assert all(not item['failures'] and not item['overflow'] for item in evidence['responsive'])

    print(json.dumps(dict(status='PASS', frozen_files=checked, source_verses=source_count,
                          browser_verse_instances=browser_verses,
                          scope='Website/text checkout; large PDF/ZIP archive audit is separate.'), ensure_ascii=False))


if __name__ == '__main__':
    check()
