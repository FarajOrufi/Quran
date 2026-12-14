"""Validate observed browser quotations, retain fingerprints, and preserve prior QA."""
import hashlib
import json
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from sync_content import APP, ROOT, OUTPUT, derive


def main():
    raw = json.loads((APP / 'tmp/local-qa-raw.json').read_text(encoding='utf-8'))
    content, _ = derive()
    lookup = {f"{s.get('index')}:{a.get('index')}": a.get('text')
              for s in ET.parse(ROOT / 'data/quran-hafs-uthmani.xml').getroot() for a in s}
    rendered_quotes = 0

    def quotes(rows):
        nonlocal rendered_quotes
        result = []
        for row in rows:
            assert row['text'] == lookup[row['ref']], f"Rendered text differs: {row['ref']}"
            result.append(dict(ref=row['ref'], sha256=hashlib.sha256(row['text'].encode('utf-8')).hexdigest()))
            rendered_quotes += 1
        return result

    by_person = {p['id']: p for p in content['profiles']}
    records = []
    for observed in raw['scenes']:
        sign = next(s for s in by_person[observed['person']]['signs'] if s['id'] == observed['id'])
        assert observed['correctTitle'] and observed['title'] == sign['title']
        assert [q['ref'] for q in observed['quotes']] == [v['reference'] for v in sign['verses']]
        assert observed['seconds'] == sign['durationSeconds']
        assert observed['backgroundRunning'] == 0
        records.append(dict(mode=observed['mode'], person=observed['person'], event=observed['id'],
                            correctTitle=True, durationSeconds=observed['seconds'], quotes=quotes(observed['quotes']),
                            backgroundRunning=0))
    mobile = [r for r in records if r['mode'] == 'mobile']
    desktop = [r for r in records if r['mode'] == 'desktop']
    expected = Counter((p['id'], s['id']) for p in content['profiles'] for s in p['signs'])
    assert Counter((r['person'], r['event']) for r in mobile) == expected
    assert len(mobile) == 90 and len({r['event'] for r in mobile}) == 82
    assert {r['person'] for r in desktop} == {p['id'] for p in content['profiles'] if p['signs']}
    assert len(desktop) == 23
    for section in ('tree', 'temporal'):
        for r in raw[section]:
            r['quotes'] = quotes(r['quotes'])
    assert len(raw['tree']) == 9
    sizes = {(r['page'], r['width']) for r in raw['responsive']}
    assert sizes == {(page, width) for page in ('journey', 'tree') for width in (320, 390, 768, 1440)}
    assert all(not r['failures'] and not r['overflow'] for r in raw['responsive'])
    assert raw['dialogPause']['activeCanvases'] == 0
    assert raw['escapeReturn']['closed'] and raw['escapeReturn']['focusReturned']
    assert not raw['consoleErrors']
    assert 6800 <= raw['timing']['hoopoeActionMs'] <= 7600
    assert 8800 <= raw['timing']['staffActionMs'] <= 9600
    assert 450 <= raw['timing']['fadeOutMs'] <= 800
    result = dict(schemaVersion=1, status='PASS', date='2026-12-14',
                  scope='Local browser viewport QA; not physical-device testing or scholarly certification.',
                  siteDataSha256=hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),
                  mobileSceneOpens=len(mobile), uniqueEvents=82, desktopStationOpens=len(desktop),
                  renderedVerseInstances=rendered_quotes, rendererObserved='software-3d',
                  rendererLimit='WebGL is disabled in the in-app browser. The same 3D models were rendered with Canvas projection. GPU path is implemented but not visually verified here.',
                  sceneModelTests='82 events at three poses; finite geometry and changing staff, wings and fire.',
                  scenes=records, tree=raw['tree'], temporal=raw['temporal'], responsive=raw['responsive'],
                  playback=raw['playback'], timing=raw['timing'], dialogPause=raw['dialogPause'],
                  escapeReturn=raw['escapeReturn'], offscreen=raw['offscreen'], consoleErrors=[])
    target = APP / 'review/local-revision-validation.json'
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({k: result[k] for k in ('status', 'mobileSceneOpens', 'uniqueEvents', 'desktopStationOpens', 'renderedVerseInstances')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
