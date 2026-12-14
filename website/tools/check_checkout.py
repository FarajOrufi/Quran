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
    assets = APP / 'public/assets'
    assert (assets / 'camel-still-v1.png').read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
    artwork = {assets / f'journey-{sheet}-v1.webp' for sheet in 'abcdf'}
    artwork.add(assets / 'camel-walk-v1.webp')
    for person in content['profiles']:
        for sign in person['signs']:
            if sign['scene'] != 'camel':
                artwork.add(assets / 'events-v1' / f"{sign['id']}.webp")
    for asset in artwork:
        with asset.open('rb') as image:
            header = image.read(12)
        assert header[:4] == b'RIFF' and header[8:] == b'WEBP', f'Invalid WebP: {asset}'

    evidence_file = APP / 'review/browser-validation.json'
    browser_verses = 0
    if evidence_file.exists():
        evidence = json.loads(evidence_file.read_text(encoding='utf-8'))
        verses = {f"{s.attrib['index']}:{a.attrib['index']}": a.attrib['text']
                  for s in ET.parse(ROOT / 'data/quran-hafs-uthmani.xml').getroot() for a in s}
        # This is the preserved proof of the published 18-symbol revision.
        # Later content proof is separate; neither file proves a newer artwork revision.
        expected_symbols = 18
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

    current_browser_verses = 0
    current_proof = APP / 'review/local-revision-validation.json'
    if current_proof.exists():
        current = json.loads(current_proof.read_text(encoding='utf-8'))
        assert current['siteDataSha256'] == hashlib.sha256(OUTPUT.read_bytes()).hexdigest(), 'Local QA covers older content'
        assert current['status'] == 'PASS' and not current['consoleErrors']
        assert current['mobileSceneOpens'] == 90 and current['desktopStationOpens'] == 23
        assert all(not r['failures'] and not r['overflow'] for r in current['responsive'])
        for record in current['scenes'] + current['tree'] + current['temporal']:
            for quote in record['quotes']:
                assert hashlib.sha256(verses[quote['ref']].encode('utf-8')).hexdigest() == quote['sha256']
                current_browser_verses += 1
        assert current_browser_verses == current['renderedVerseInstances']

    layout = json.loads((APP / 'review/circle-layout-audit-2026-12-15.json').read_text(encoding='utf-8'))
    assert layout['status'] == 'PASS'
    assert len(layout['events']) == 270 and not any(r['failures'] for r in layout['events'])
    assert {r['width'] for r in layout['responsive']} == {320, 390, 768, 1440, 1920}
    for row in layout['responsive']:
        assert not row['overflow'] and len(row['stations']) == 25
        for station in row['stations']:
            assert not station['failures']
            disc = station['disc']
            if disc:
                assert abs(disc['width'] - disc['height']) < 0.1
                assert abs(disc['ratio'] - 0.4) < 0.001
                assert abs(disc['x'] - 0.75) < 0.001
    for relative, expected in layout['sourceSha256'].items():
        path = (APP / relative).resolve()
        assert path.is_relative_to(APP.resolve())
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, f'Circle QA is stale: {relative}'

    artwork_audit = APP / 'review/illustration-audit-2026-12-15.json'
    artwork_audit_current = False
    if artwork_audit.exists():
        artwork = json.loads(artwork_audit.read_text(encoding='utf-8'))
        assert artwork['status'] == 'PASS'
        for relative, expected in artwork['sourceSha256'].items():
            # The separate, newly measured layout proof supersedes only CSS.
            # Keep the original runtime audit and its original hashes intact.
            if relative == 'src/scenes.css' and layout['supersedes'].get(relative) == expected:
                continue
            path = (APP / relative).resolve()
            assert path.is_relative_to(APP.resolve())
            assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, f'Artwork QA is stale: {relative}'
        artwork_audit_current = True

    print(json.dumps(dict(status='PASS', frozen_files=checked, source_verses=source_count,
                          historical_browser_verse_instances=browser_verses,
                          current_browser_verse_instances=current_browser_verses,
                          illustration_audit_matches_source=artwork_audit_current,
                          circle_layout_audit_matches_source=True,
                          scope='Website/text checkout; large PDF/ZIP archive audit is separate.'), ensure_ascii=False))


if __name__ == '__main__':
    check()
