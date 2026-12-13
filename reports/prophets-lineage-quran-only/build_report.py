"""Build a Quran-only Arabic study, extracting every Quran quotation verbatim.

All outputs stay beside this script. Reference data and archived sources are read-only.
Search keys below are deliberately lossy and never used as Quran quotations.
"""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPORT = HERE / 'PROPHETS-LINEAGE-QURAN-ONLY-AR.md'
VERSION = '1.0'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save_json(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


# These summaries are editorial prose, not Quran quotations.
# (id, display name, summary, source references)
PROFILES = [
    ('p01', 'آدم', 'زوج وابنان بلا أسماء؛ ذرية عامة؛ لا سلسلة أسماء إلى نبي تالٍ', ['5:27', '7:27', '19:58']),
    ('p02', 'إدريس', 'لا قريب مسمى في موضعي التسمية؛ توقف', ['19:56', '21:85']),
    ('p03', 'نوح', 'ابن وامرأة دون اسم؛ ذرية باقية غير مفصلة', ['11:42', '37:77', '66:10']),
    ('p04', 'هود', 'صلة بعاد لا أبوة شخصية مسماة؛ توقف', ['7:65', '26:124']),
    ('p05', 'صالح', 'صلة بثمود لا أبوة شخصية مسماة؛ توقف', ['7:73', '26:142']),
    ('p06', 'إبراهيم', 'آزر في موضع أبيه ق1؛ إسماعيل وإسحاق ق2؛ ذرية أوسع ق3', ['6:74', '14:39', '29:27']),
    ('p07', 'لوط', 'امرأة وبنات دون أسماء؛ لا قرابة نسب مسماة بإبراهيم', ['11:78', '29:26', '66:10']),
    ('p08', 'إسماعيل', 'بنوة لإبراهيم بدلالة الهبة على الكبر ق2؛ لا أبناء مسمين', ['14:39', '19:55']),
    ('p09', 'إسحاق', 'بنوة لإبراهيم بسياق الولادة ق2؛ يعقوب في البشارة من ورائه ق4', ['11:71', '11:72', '14:39']),
    ('p10', 'يعقوب', 'أبو يوسف بتعيين الحوار ق1؛ الآباء الأقدمون دون ضبط كل جيل', ['2:133', '12:38', '12:68', '12:84']),
    ('p11', 'يوسف', 'أبوه يعقوب بالسياق؛ إبراهيم وإسحاق من آبائه ق3؛ إخوة بلا أسماء', ['12:4', '12:38', '12:69']),
    ('p12', 'شعيب', 'لا قريب مسمى؛ لا يعيّن النص أنه أبو زوجة موسى', ['7:85', '28:27']),
    ('p13', 'أيوب', 'أهل دون أسماء أو تفصيل قرابة؛ توقف', ['21:84', '38:43']),
    ('p14', 'ذو الكفل', 'لا قرابة مسماة؛ تحفظ في دعوى تصريح فردي بصفته نبيًا', ['21:85', '21:86', '38:48']),
    ('p15', 'موسى', 'أخو هارون ق1؛ أم وأخت وأهل غير مسمين', ['20:30', '28:7', '28:11']),
    ('p16', 'هارون', 'أخو موسى ق1؛ لا آباء أو أبناء مسمون؛ نداء مريم يفصل عنه', ['19:53', '19:28', '20:30']),
    ('p17', 'داود', 'سليمان موهوب له ووارث له ق4؛ لا عبارة ابن فردية', ['38:30', '27:16']),
    ('p18', 'سليمان', 'صلة الهبة والوراثة بداود ق4؛ لا ذرية مسماة', ['27:16', '38:30', '38:34']),
    ('p19', 'إلياس', 'لا قريب مسمى؛ توقف', ['6:85', '37:123']),
    ('p20', 'اليسع', 'لا قريب مسمى؛ توقف', ['6:86', '38:48']),
    ('p21', 'يونس', 'لا قريب مسمى؛ توقف', ['4:163', '37:139']),
    ('p22', 'زكريا', 'أبو يحيى بسياق البشارة ق2؛ كفالة مريم لا تثبت أبوة', ['3:37', '3:38', '3:39', '19:7']),
    ('p23', 'يحيى', 'ابن زكريا ق2؛ أم غير مسماة؛ لا ذرية مسماة', ['3:39', '19:7', '19:14']),
    ('p24', 'عيسى', 'ابن مريم ابنة عمران ق1؛ جد أمومي بجمع الرابطتين', ['19:34', '66:12']),
    ('p25', 'محمد', 'بنات وأزواج دون أسماء؛ لا أسماء آباء أو سلسلة إلى إسماعيل', ['33:40', '33:50', '33:59']),
]

# Relations deliberately retain uncertainty rather than silently exporting
# every contextual association as a biological father-to-son edge.
RELATIONS = [
    ('aazar', 'ibrahim', 'father_of', 'ق1', True, ['6:74'], 'أبوة كما يصفها النص'),
    ('ibrahim', 'ismail', 'parenthood_from_birth_context', 'ق2', True, ['14:35', '14:39'], 'بنوة بدلالة سياق الهبة على الكبر'),
    ('ibrahim', 'ishaq', 'parenthood_from_birth_context', 'ق2', True, ['11:69', '11:71', '11:72', '14:39'], 'بنوة بسياق البشارة والولادة'),
    ('ibrahim', 'yaqub', 'broader_family_ancestry', 'ق3', None, ['11:71', '19:49', '29:27'], 'مقطع ذرية؛ لا يحدد هذا الرابط جيلًا مباشرًا'),
    ('ibrahim', 'yusuf', 'ancestor_of', 'ق3', False, ['12:6', '12:38'], 'من آباء يوسف؛ دون إحصاء الوسائط'),
    ('ishaq', 'yusuf', 'ancestor_of', 'ق3', False, ['12:6', '12:38'], 'من آباء يوسف؛ دون إحصاء الوسائط'),
    ('ishaq', 'yaqub', 'birth_announcement_succession', 'ق4', None, ['11:71', '21:72'], 'بشارة يعقوب من وراء إسحاق؛ لا يصدر كسهم أبوة مباشرة'),
    ('yaqub', 'yusuf', 'father_of_identified_by_narrative', 'ق1', True, ['12:4', '12:38', '12:68', '12:83', '12:84', '12:99', '12:100'], 'الأبوة صريحة والاسم معين بجمع القصة'),
    ('musa', 'harun', 'brother_of', 'ق1', None, ['19:53', '20:29', '20:30', '28:34'], 'أخوّة؛ ليست رابط أبوة'),
    ('zakariya', 'yahya', 'parenthood_from_birth_context', 'ق2', True, ['3:38', '3:39', '3:40', '19:7', '19:8', '21:89', '21:90'], 'بنوة بسياق دعاء الذرية والبشارة بالغلام'),
    ('dawud', 'sulayman', 'gift_and_inheritance', 'ق4', None, ['38:30', '27:16'], 'الهبة والوراثة؛ لا يصدر كسهم أبوة مباشرة'),
    ('imran', 'maryam', 'father_of', 'ق1', True, ['66:12', '3:35', '3:36'], 'مريم ابنة عمران'),
    ('maryam', 'isa', 'mother_of', 'ق1', True, ['3:45', '19:20', '19:22', '19:34'], 'عيسى ابن مريم'),
    ('imran', 'isa', 'maternal_grandfather_from_two_explicit_links', 'ق1-مركب', False, ['66:12', '19:34'], 'نتيجة جمع أبوة عمران لمريم وأمومة مريم لعيسى'),
    ('maryam', 'harun_in_maryam_address', 'address_as_sister_identity_unresolved', 'ق4', None, ['19:28'], 'يحفظ نداء الأخوّة؛ لا يدمج الطرف الثاني بهارون أخي موسى'),
]

NAME_VARIANTS = {
    'آدم': ['ادم'], 'إدريس': ['ادريس'], 'نوح': ['نوح'], 'هود': ['هود'],
    'صالح': ['صالح'], 'إبراهيم': ['ابراهيم'], 'لوط': ['لوط'],
    'إسماعيل': ['اسماعيل'], 'إسحاق': ['اسحاق'], 'يعقوب': ['يعقوب'],
    'يوسف': ['يوسف'], 'شعيب': ['شعيب'], 'أيوب': ['ايوب'],
    'ذو الكفل': ['ذا الكفل', 'ذو الكفل'], 'موسى': ['موسى'],
    'هارون': ['هارون'], 'داود': ['داود', 'داوود'], 'سليمان': ['سليمان'],
    'إلياس': ['الياس'], 'اليسع': ['اليسع'], 'يونس': ['يونس'],
    'زكريا': ['زكريا'], 'يحيى': ['يحيى'], 'عيسى': ['عيسى'],
    'محمد': ['محمد'], 'أحمد': ['احمد'], 'إسرائيل': ['اسرائيل', 'اسراءيل'],
    'مريم': ['مريم'], 'عمران': ['عمران'], 'آزر': ['ازر'],
}


def search_key(text):
    # Only this separate, in-memory retrieval representation is simplified.
    # No NFC/NFKC or changes are applied to reference text or quotations.
    text = text.translate(str.maketrans({'ٰ': 'ا', 'ۥ': 'و', 'ۦ': 'ي', 'ۧ': 'ي'}))
    text = ''.join(c for c in text if not unicodedata.category(c).startswith('M')
                   and c not in 'ـ\u200c\u200d')
    return text.translate(str.maketrans({'ٱ': 'ا', 'أ': 'ا', 'إ': 'ا', 'آ': 'ا'})).replace('ءا', 'ا')


def main():
    subprocess.run([sys.executable, str(ROOT / 'tools/verify_project.py')], cwd=ROOT, check=True)
    md_bytes = (ROOT / 'data/quran-hafs-uthmani.md').read_bytes()
    xml_bytes = (ROOT / 'data/quran-hafs-uthmani.xml').read_bytes()
    md_text = md_bytes.decode('utf-8', errors='strict')
    xml_root = ET.fromstring(xml_bytes)
    verses = {f"{int(s.attrib['index'])}:{int(a.attrib['index'])}": a.attrib['text']
              for s in xml_root for a in s}
    chapter_names = {int(s.attrib['index']): s.attrib['name'] for s in xml_root}
    md_verses = {f'{int(s)}:{int(a)}': t for s, a, t in
                 re.findall(r'^### ([0-9]+):([0-9]+)\n\n([^\n]+)\n', md_text, re.M)}
    assert len(verses) == len(md_verses) == 6236 and verses == md_verses
    source_hashes = {'data/quran-hafs-uthmani.md': sha(md_bytes),
                     'data/quran-hafs-uthmani.xml': sha(xml_bytes)}
    template_bytes = (HERE / 'report-template.md').read_bytes()
    template = template_bytes.decode('utf-8')
    table = ['| البطاقة | الاسم | حصيلة النسب في حدود القرآن | أدلة مختارة |',
             '|---|---|---|---|']
    for pid, name, summary, refs in PROFILES:
        table.append(f"| [{pid}](#{pid}) | {name} | {summary} | " + '، '.join('{{ref:' + r + '}}' for r in refs) + ' |')
    template = template.replace('{{overview}}', '\n'.join(table))
    refs = set(re.findall(r'\{\{ref:([0-9]+:[0-9]+)\}\}', template))
    for _, _, _, _, _, edge_refs, _ in RELATIONS:
        refs.update(edge_refs)
    ordered_refs = sorted(refs, key=lambda x: tuple(map(int, x.split(':'))))
    assert all(r in verses for r in refs)

    def reference(match):
        r = match.group(1)
        s, a = map(int, r.split(':'))
        return f'[{chapter_names[s]} {s}:{a}](#q-{s}-{a})'

    rendered = re.sub(r'\{\{ref:([0-9]+:[0-9]+)\}\}', reference, template)
    appendix = []
    evidence_records = []
    for r in ordered_refs:
        s, a = map(int, r.split(':'))
        quote = verses[r]
        assert quote == md_verses[r]
        appendix += [f'<a id="q-{s}-{a}"></a>', '', f'### {chapter_names[s]} — {s}:{a}', '',
                     f'> {quote}', '']
        evidence_records.append({'reference': r, 'sura': s, 'aya': a,
                                 'sura_name': chapter_names[s], 'text': quote,
                                 'sha256_utf8': sha(quote.encode('utf-8'))})

    # The unchanged original license is already preserved in the reference MD.
    license_text = md_text.split('```text\n', 1)[1].rsplit('```', 1)[0]
    assert '# PLEASE DO NOT REMOVE OR CHANGE THIS COPYRIGHT BLOCK' in license_text
    verification_text = (
        f'- نجح `python tools/verify_project.py` قبل توليد التقرير.\n'
        f'- قورنت نصوص الآيات الـ6236 بين XML وMarkdown حرفيًا: صفر اختلاف.\n'
        f'- أُدرجت {len(ordered_refs)} آية كاملة مختلفة في ملحق الأدلة، '
        f'وطابقت كل واحدة XML وMarkdown محرفًا بمحرف.\n'
        '- فُحصت إحالات التقرير الداخلية وارتباط كل اقتباس بمرجعه، وأُبقي إشعار المصدر.\n'
        '- تفاصيل قابلة للقراءة الآلية في `validation.json`، وأصول الآيات في `evidence.json`.'
    )
    rendered = rendered.replace('{{verification}}', verification_text).replace('{{evidence}}', '\n'.join(appendix)).replace('{{license}}', license_text)
    rendered = re.sub(r'(<a id="[^"]+"></a>)\n(?=###)', r'\1\n\n', rendered)
    assert '{{' not in rendered
    REPORT.write_text(rendered, encoding='utf-8', newline='\n')

    name_index = []
    for name, variants in NAME_VARIANTS.items():
        pattern = re.compile(r'(?<![\u0621-\u064a])(?:يا)?(?:[وفبلك])?(?:' +
                             '|'.join(re.escape(v) for v in variants) + r')(?:ا)?(?![\u0621-\u064a])')
        found = [r for r, text in verses.items() if pattern.search(search_key(text))]
        excluded = []
        if name == 'هود':
            excluded = ['2:111', '2:135', '2:140']  # Religious description, not the prophet's name.
        if name == 'صالح':
            accepted = {'7:73', '7:75', '7:77', '11:61', '11:62', '11:66', '11:89', '26:142', '27:45'}
            excluded = [r for r in found if r not in accepted]  # Adjectives / acts, not the name.
        if name == 'يحيى':
            excluded = ['8:42', '20:74', '87:13', '46:33', '75:40']  # Verb forms.
        found = [r for r in found if r not in excluded]
        assert found, f'No matches for {name}'
        name_index.append({'name': name, 'verse_references': found,
                           'distinct_verse_count': len(found),
                           'excluded_non_name_candidates': [r for r in verses if r in excluded]})
    save_json('name-index.json', {
        'version': VERSION, 'source_hashes': source_hashes,
        'scope': 'فهرس آيات ورود التسمية؛ لا يعد تكرار الاسم داخل الآية ولا آيات الضمائر والسياقات كلها.',
        'search_representation': 'مفاتيح مشتقة منفصلة في الذاكرة: توسيع ألف/واو/ياء صغيرة محددة، حذف العلامات المركبة والتطويل ووصلتي ZWNJ/ZWJ، توحيد صور الألف، واختزال ءا. لا تطبق على النص المرجعي أو الاقتباسات، ولا تستخدم للاقتباس. لا NFC أو NFKC.',
        'context_review': 'راجعت الدراسة مواضع القرابة وسياقاتها، وأضافت آياتها إلى evidence.json مستقلة عن فهرس الأسماء.',
        'names': name_index,
    })
    save_json('evidence.json', {'version': VERSION, 'source_hashes': source_hashes,
                               'scope': 'آيات قرآنية كاملة مقتبسة حرفيًا من XML ومطابقة لـMarkdown؛ ليست تعليقات التقرير نصًا قرآنيًا.',
                               'verse_count': len(evidence_records), 'verses': evidence_records,
                               'license_verbatim': license_text})
    save_json('relations.json', {
        'version': VERSION,
        'scope': 'روابط مختارة من الدراسة لا شجرة أنساب شاملة. ق3 وق4 لا تصدر كأبوة مباشرة. غياب الرابط لا ينفي وجود القرابة.',
        'report': REPORT.name,
        'grade_definitions': {
            'ق1': 'لفظ قرابة صريح؛ قد يعين الاسم من الحوار المتصل',
            'ق2': 'أبوة أو بنوة بدلالة سياق البشارة والولادة والهبة على الكبر',
            'ق3': 'آباء أو ذرية دون ضبط كل جيل',
            'ق4': 'صلة أو تسمية تحفظ دون الجزم بدرجة نسب مباشرة',
            'ق1-مركب': 'استنتاج قرابة من جمع رابطتين صريحتين مع التصريح بأنه استنتاج',
        },
        'profiles': [{'id': pid, 'name': name, 'summary': summary, 'references': rs}
                     for pid, name, summary, rs in PROFILES],
        'additional_designations': [
            {'name': 'أحمد', 'references': ['61:6'], 'named_lineage': None,
             'identity_policy': 'لا يفترض هذا السجل شخصًا إضافيًا ولا يبني نسبًا على اختلاف التسمية.'},
            {'name': 'إسرائيل', 'references': ['3:93', '19:58'],
             'identity_policy': 'لا مساواة آلية باسم يعقوب ولا نبوة فردية مستنتجة من الاسم وحده.'},
        ],
        'entity_labels': {'aazar': 'آزر', 'ibrahim': 'إبراهيم', 'ismail': 'إسماعيل',
                          'ishaq': 'إسحاق', 'yaqub': 'يعقوب', 'yusuf': 'يوسف',
                          'musa': 'موسى', 'harun': 'هارون أخو موسى',
                          'zakariya': 'زكريا', 'yahya': 'يحيى', 'dawud': 'داود',
                          'sulayman': 'سليمان', 'imran': 'عمران أبو مريم',
                          'maryam': 'مريم', 'isa': 'عيسى',
                          'harun_in_maryam_address': 'هارون في نداء مريم؛ الهوية غير مدمجة'},
        'relations': [{'from': f, 'to': t, 'type': typ, 'grade': grade,
                       'direct_parent_child_generation': direct,
                       'references': rs, 'editorial_description': desc}
                      for f, t, typ, grade, direct, rs, desc in RELATIONS],
    })

    # Read back the artifact, rather than checking only values in memory.
    saved = REPORT.read_bytes().decode('utf-8', errors='strict')
    quote_pairs = re.findall(r'<a id="q-([0-9]+)-([0-9]+)"></a>\n\n### [^\n]+\n\n> ([^\n]+)\n', saved)
    assert len(quote_pairs) == len(ordered_refs)
    assert len({(s, a) for s, a, _ in quote_pairs}) == len(quote_pairs)
    assert all(verses[f'{int(s)}:{int(a)}'] == t for s, a, t in quote_pairs)
    anchors = re.findall(r'<a id="([^"]+)"></a>', saved)
    assert len(anchors) == len(set(anchors))
    links = re.findall(r'\]\(#([^\)]+)\)', saved)
    assert set(links).issubset(set(anchors))
    assert len(re.findall(r'^### 5\.[0-9]+ ', saved, re.M)) == 26
    assert license_text in saved
    for path, expected in source_hashes.items():
        assert sha((ROOT / path).read_bytes()) == expected
    save_json('validation.json', {
        'status': 'PASS', 'version': VERSION, 'report': REPORT.name,
        'report_sha256': sha(REPORT.read_bytes()),
        'template_sha256': sha(template_bytes), 'source_hashes': source_hashes,
        'primary_profile_count': len(PROFILES), 'additional_ahmad_section': True,
        'source_verse_fields_compared': len(verses),
        'source_md_xml_differences': 0, 'full_verse_quotations': len(quote_pairs),
        'quotation_differences': 0, 'internal_link_count': len(links),
        'broken_internal_links': 0, 'duplicate_anchors': 0,
        'license_preserved_verbatim': True, 'reference_files_unchanged': True,
        'project_verification_command': 'python tools/verify_project.py',
        'project_verification_exit_code': 0,
        'scope': 'فحص سلامة النصوص والروابط والاشتقاق؛ ليس تصديقًا علميًا آليًا على جميع استنتاجات القرابة.',
    })
    print(json.dumps({'report': str(REPORT), 'quoted_verses': len(quote_pairs),
                      'profiles': len(PROFILES), 'named_designations_indexed': len(name_index),
                      'validation': 'PASS'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
