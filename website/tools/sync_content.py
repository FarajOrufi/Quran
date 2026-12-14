"""Derive UI data from the curator's dataset, without changing reference text."""
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from scene_catalog import SCENES, VISUAL_NOTES

APP = Path(__file__).resolve().parents[1]
ROOT = APP.parent
SOURCE = ROOT / 'reports/prophets-lineage-quran-only/prophets-ui-quran-only.v1.json'
OUTPUT = APP / 'src/content/journey.json'
EXPANDED = ROOT / 'reports/prophets-lineage-quran-only/miracles-study-v1'
CHRONOLOGY = APP / 'content-sources/islamic-chronology.v1.json'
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
    sura_names = {s.attrib['index']: s.attrib['name'] for s in xml}
    evidence = source['evidence_by_ref']
    for ref, verse in evidence.items():
        if verse['text'] != xml_verses[ref]:
            raise ValueError(f'Quotation mismatch with XML: {ref}')
        if hashlib.sha256(verse['text'].encode('utf-8')).hexdigest() != verse['sha256_utf8']:
            raise ValueError(f'Quotation fingerprint mismatch: {ref}')

    expanded = json.loads((EXPANDED / 'miracles-inventory.json').read_bytes())
    expanded_evidence = json.loads((EXPANDED / 'miracles-evidence.json').read_bytes())
    validation = json.loads((EXPANDED / 'validation.json').read_bytes())
    for verse in expanded_evidence['verses']:
        ref = verse['reference']
        assert verse['text'] == xml_verses[ref], f'Expanded quotation mismatch: {ref}'
        assert hashlib.sha256(verse['text'].encode()).hexdigest() == verse['sha256_utf8']
        evidence[ref] = dict(text=verse['text'], sha256_utf8=verse['sha256_utf8'],
                             sura_name_ar=sura_names[ref.split(':')[0]], aya=int(ref.split(':')[1]))
    expanded_events = {event['id']: event for event in expanded['events']}
    assert set(expanded_events) == set(SCENES), 'Every event needs explicit scene and timing settings'
    assert all(3 <= s['durationSeconds'] <= 9 for s in SCENES.values())
    tafsir_sources = {s['id']: s for s in validation['used_tafsir_sources']}
    chronology = json.loads(CHRONOLOGY.read_bytes())
    for verse in chronology['quran_quotes']:
        assert verse['text'] == xml_verses[verse['ref']]
        ref = verse['ref']
        evidence.setdefault(ref, dict(text=xml_verses[ref], sura_name_ar=verse['sura'], aya=int(ref.split(':')[1])))

    def verses(refs):
        return [dict(reference=ref, suraName=evidence[ref]['sura_name_ar'],
                     aya=evidence[ref]['aya'], text=evidence[ref]['text']) for ref in refs]

    def sign(event_id, person_id):
        event = expanded_events[event_id]
        hint = source['events'].get(event_id, {}).get('symbol_hint')
        notes = list(event['limits_ar'])
        role = event.get('person_roles_ar', {}).get(person_id)
        if role and role != 'ترد الواقعة أو الدلالة في قصته':
            notes.insert(0, role)
        config = SCENES[event_id]
        return dict(id=event_id, title=event['title_ar'], description=event['description_ar'],
                    kind=expanded['categories'][event['category']], category=event['category'],
                    icon=ICONS.get(hint['key']) if hint else None,
                    note=' '.join(notes), verses=verses(event['refs']), **config,
                    visualNote=VISUAL_NOTES.get(config['scene'], 'تصور فني رمزي للشيء، لا توثيق لهيئته التاريخية.'),
                    commentarySources=[dict(title=sid.split('-')[0], url=tafsir_sources[sid]['url'])
                                       for sid in event.get('tafsir_ids', []) if sid in tafsir_sources])

    cards = {card['id']: card for card in source['cards']}
    profiles = []
    by_name = {card['name_ar']: card['id'] for card in cards.values()}
    by_name['محمد ﷺ'] = 'muhammad'
    for chronological in chronology['rows']:
        person_id = by_name[chronological['name']]
        card = cards[person_id]
        signs = [sign(event_id, person_id) for event_id, event in expanded_events.items()
                 if person_id in event['person_ids']]
        symbol_sign = next((s for s in signs if s['id'] == card['primary_highlight_id']), None)
        symbol_sign = symbol_sign or next(iter(signs), None)
        if symbol_sign:
            signs = [symbol_sign] + [s for s in signs if s != symbol_sign]
        chrono = dict(status=chronological['status'], relation=chronological['relation'],
                      limits=chronological['limits'], verses=verses(chronological['verses']),
                      hadiths=[h for h in chronology['hadith_quotes'] if h['id'] in chronological['hadiths']],
                      sourceUrl='https://islamqa.info/ar/answers/276637')
        profiles.append(dict(id=person_id, name=card['name_ar'], honorific=card['honorific_ar'],
                             summary=card['brief_ar'], verses=verses(card['brief_refs']),
                             qualification=('في نبوته خلاف عند أهل العلم؛ أُدرج في القائمة المشهورة مع بيان هذا الخلاف.'
                                            if person_id == 'dhul_kifl' else None),
                             chronology=chrono, signs=signs, symbolSign=symbol_sign))
    assert profiles[0]['id'] == 'adam' and profiles[-1]['id'] == 'muhammad'
    assert len({p['id'] for p in profiles}) == len(profiles) == 25
    # All relation quotations also come directly from the immutable XML.
    relations_source = json.loads((SOURCE.parent / 'relations.json').read_bytes())
    relation_rows = []
    labels = dict(relations_source['entity_labels'])
    labels.update({p['id']: p['name'] for p in profiles})
    for index, relation in enumerate(relations_source['relations']):
        if relation['from'] not in labels or relation['to'] not in labels:
            continue
        refs = relation['references']
        for ref in refs:
            evidence.setdefault(ref, dict(text=xml_verses[ref], sura_name_ar=sura_names[ref.split(':')[0]], aya=int(ref.split(':')[1])))
        supplemental = {
            ('ishaq', 'yaqub'): dict(label='بنوة ثابتة في السنة', description='يذكر الحديث الصحيح يوسف ابن يعقوب ابن إسحاق ابن إبراهيم، فيثبت بنوة يعقوب لإسحاق. تحفظ درجة الدراسة القرآنية الأصلية لبيان دلالة الآيات وحدها، ويضاف إليها دليل السنة هنا.', title='صحيح البخاري 3382 — حديث ابن عمر', url='https://sunnah.com/bukhari:3382'),
            ('dawud', 'sulayman'): dict(label='بنوة في التفسير الإسلامي', description='يقرر تفسير ابن كثير عند ص 38:30 بنوة سليمان لداود، مع تفسير الوراثة في النبوة. تحفظ درجة الدراسة القرآنية الأصلية لدلالة لفظ الهبة والوراثة، ويضاف بيان المفسر هنا.', title='تفسير ابن كثير — ص 38:30', url='https://quran.ksu.edu.sa/tafseer/katheer/sura38-aya30.html'),
        }.get((relation['from'], relation['to']))
        relation_rows.append(dict(id=f'kinship-{index}', **relation, label=relation['editorial_description'], verses=verses(refs), islamicSupplement=supplemental,
                                  displayDirectParent=relation['direct_parent_child_generation'] is True or supplemental is not None))
    tree = dict(labels=labels, relations=relation_rows, gradeDefinitions=relations_source['grade_definitions'])
    return dict(sourceDataset=str(SOURCE.relative_to(ROOT)).replace('\\', '/'),
                sourceSha256=hashlib.sha256(source_bytes).hexdigest(),
                expandedSource='reports/prophets-lineage-quran-only/miracles-study-v1/miracles-inventory.json',
                expandedSha256=hashlib.sha256((EXPANDED / 'miracles-inventory.json').read_bytes()).hexdigest(),
                chronologySource='website/content-sources/islamic-chronology.v1.json',
                chronologySha256=hashlib.sha256(CHRONOLOGY.read_bytes()).hexdigest(),
                tradition='islam', license=source['license'], editorialOrder=dict(
                    ids=[p['id'] for p in profiles], description='اختيار عرض من بحث إسلامي؛ حدود العلاقات والخلاف ظاهرة، ولا يدعي ترتيبًا قطعيًا كاملًا.'),
                tree=tree, profiles=profiles), len(evidence)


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
