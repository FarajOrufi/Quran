"""Derive UI data from the curator's dataset, without changing reference text."""
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
ROOT = APP.parent
SOURCE = ROOT / 'reports/prophets-lineage-quran-only/prophets-ui-quran-only.v1.json'
OUTPUT = APP / 'src/content/journey.json'
ICONS = {
    'learning_marks': 'learning', 'ship': 'ship', 'camel_water': 'camel',
    'flame': 'fire', 'foundation': 'foundation', 'shirt': 'shirt',
    'scales': 'scales', 'water_ripples': 'water', 'staff': 'staff',
    'parted_waves': 'waves', 'rock_springs': 'water', 'open_book': 'book',
    'bent_metal': 'metal', 'mountain_lines': 'mountain', 'wind_lines': 'wind',
    'hoopoe': 'hoopoe', 'empty_throne': 'chair', 'sea_waves': 'waves',
    'gourd_leaf': 'plant', 'three_marks': 'three_marks', 'empty_cradle': 'cradle',
}


def derive():
    source_bytes = SOURCE.read_bytes()
    source = json.loads(source_bytes)
    for name, expected in source['source_hashes'].items():
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f'Reference fingerprint changed: {name}')
    xml = ET.parse(ROOT / 'data/quran-hafs-uthmani.xml').getroot()
    xml_verses = {f"{s.attrib['index']}:{a.attrib['index']}": a.attrib['text'] for s in xml for a in s}
    evidence = source['evidence_by_ref']
    for ref, verse in evidence.items():
        if verse['text'] != xml_verses[ref]:
            raise ValueError(f'Quotation mismatch with XML: {ref}')
        if hashlib.sha256(verse['text'].encode('utf-8')).hexdigest() != verse['sha256_utf8']:
            raise ValueError(f'Quotation fingerprint mismatch: {ref}')

    def verses(refs):
        return [dict(reference=ref, suraName=evidence[ref]['sura_name_ar'],
                     aya=evidence[ref]['aya'], text=evidence[ref]['text']) for ref in refs]

    def sign(event_id, person_id):
        event = source['events'][event_id]
        hint = event['symbol_hint']
        notes = list(event['limits_ar'])
        role = event.get('person_roles_ar', {}).get(person_id)
        if role and role != 'ترد الواقعة أو الدلالة في قصته':
            notes.insert(0, role)
        return dict(id=event_id, title=event['title_ar'], description=event['description_ar'],
                    kind=event['category_label_ar'], category=event['category'],
                    icon=ICONS.get(hint['key']) if hint else None,
                    note=' '.join(notes), verses=verses(event['refs']))

    cards = {card['id']: card for card in source['cards']}
    profiles = []
    for person_id in source['editorial_order']['ids']:
        card = cards[person_id]
        signs = [sign(event_id, person_id) for event_id in card['highlight_ids']]
        symbol_sign = next((s for s in signs if s['id'] == card['primary_highlight_id']), None)
        if not card['symbol_hint']:
            symbol_sign = None
        if symbol_sign and not symbol_sign['icon']:
            raise ValueError(f'Missing visual mapping for primary symbol: {person_id}')
        profiles.append(dict(id=person_id, name=card['name_ar'], honorific=card['honorific_ar'],
                             summary=card['brief_ar'], verses=verses(card['brief_refs']),
                             qualification=card['prophetic_status']['qualification_ar']
                             if card['prophetic_status']['requires_visible_qualification'] else None,
                             signs=signs, symbolSign=symbol_sign))
    assert profiles[0]['id'] == 'adam' and profiles[-1]['id'] == 'muhammad'
    assert len({p['id'] for p in profiles}) == len(profiles) == 25
    return dict(sourceDataset=str(SOURCE.relative_to(ROOT)).replace('\\', '/'),
                sourceSha256=hashlib.sha256(source_bytes).hexdigest(),
                license=source['license'], editorialOrder=source['editorial_order'], profiles=profiles), len(evidence)


if __name__ == '__main__':
    result, quotation_count = derive()
    serialized = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
    if '--check' in sys.argv:
        if OUTPUT.read_text(encoding='utf-8') != serialized:
            raise SystemExit('UI content differs from the source-derived output. Run sync_content.py.')
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(serialized, encoding='utf-8', newline='\n')
        (APP / 'public/TANZIL-LICENSE.txt').write_text(result['license']['notice_verbatim'], encoding='utf-8', newline='\n')
    print(json.dumps(dict(status='PASS', profiles=len(result['profiles']),
                          primary_symbols=sum(bool(p['symbolSign']) for p in result['profiles']),
                          source_quotations_checked=quotation_count,
                          unicode_normalization=False), ensure_ascii=False))
