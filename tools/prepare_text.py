"""Prepare byte-identical TXT/XML copies and a lossless Markdown presentation.

Never normalizes Unicode, strips diacritics, or reconstructs Quran text by hand.
"""
from pathlib import Path
import hashlib
import json
import re
import shutil
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'sources' / 'tanzil'
DATA = ROOT / 'data'
REVIEW = ROOT / 'review'

def digest(b):
    return hashlib.sha256(b).hexdigest()

def source_records():
    raw = (SOURCE / 'quran-uthmani-numbered.txt').read_bytes()
    decoded = raw.decode('utf-8', errors='strict')
    rows = []
    for line in decoded.splitlines():
        if not line or line.startswith('#'):
            continue
        s, a, text = line.split('|', 2)
        assert text and '\ufffd' not in text
        rows.append((int(s), int(a), text))
    return raw, rows

def verify_text(write_report=True):
    raw, rows = source_records()
    meta = ET.parse(SOURCE / 'quran-data.xml').getroot()
    chapters = list(meta.find('suras'))
    expected_ids = [(int(s.attrib['index']), a) for s in chapters
                    for a in range(1, int(s.attrib['ayas']) + 1)]
    assert len(chapters) == 114 and len(expected_ids) == 6236
    assert [(s, a) for s, a, _ in rows] == expected_ids
    xml = ET.parse(SOURCE / 'quran-uthmani.xml').getroot()
    assert xml.tag == 'quran' and len(xml) == 114
    xml_rows = []
    xml_verses = []
    basmalas = {}
    for chapter in xml:
        s = int(chapter.attrib['index'])
        assert chapter.attrib['name'] == chapters[s-1].attrib['name']
        for aya in chapter:
            assert aya.tag == 'aya'
            a = int(aya.attrib['index'])
            text = aya.attrib['text']
            basmala = aya.attrib.get('bismillah')
            if basmala is not None:
                assert a == 1 and s not in (1, 9)
                basmalas[s] = basmala
            combined = (basmala + ' ' if basmala is not None else '') + text
            xml_rows.append((s, a, combined))
            xml_verses.append((s, a, text))
    assert list(basmalas) == [s for s in range(1, 115) if s not in (1, 9)]
    assert xml_rows == rows, 'Numbered TXT and XML exports differ'
    plain_lines = [line for line in (SOURCE / 'quran-uthmani-plain.txt').read_bytes().decode('utf-8').splitlines()
                   if line and not line.startswith('#')]
    assert plain_lines == [t for _, _, t in rows], 'Plain TXT export differs'
    for src, dst in [('quran-uthmani-numbered.txt', 'quran-hafs-uthmani.txt'),
                     ('quran-uthmani.xml', 'quran-hafs-uthmani.xml')]:
        assert (SOURCE / src).read_bytes() == (DATA / dst).read_bytes(), f'Copy differs: {dst}'
    md_bytes = (DATA / 'quran-hafs-uthmani.md').read_bytes()
    md = md_bytes.decode('utf-8', errors='strict')
    parsed = [(int(s), int(a), text) for s, a, text in
              re.findall(r'^### ([0-9]+):([0-9]+)\n\n([^\n]+)\n', md, re.M)]
    assert parsed == xml_verses, 'Markdown verse fields differ in code points or order'
    md_basmalas = {int(s): text for s, text in
                   re.findall(r'^<!-- bismillah:([0-9]+) -->\n([^\n]+)\n', md, re.M)}
    assert md_basmalas == basmalas, 'Markdown opening basmalas differ'
    composed = [(s, a, (md_basmalas[s]+' ' if a==1 and s in md_basmalas else '')+text)
                for s,a,text in parsed]
    assert composed == rows, 'Markdown cannot reconstruct source TXT records exactly'
    license_text = raw.decode('utf-8').split('# PLEASE DO NOT REMOVE OR CHANGE THIS COPYRIGHT BLOCK', 1)[1]
    license_block = '# PLEASE DO NOT REMOVE OR CHANGE THIS COPYRIGHT BLOCK' + license_text
    assert license_block in md, 'Tanzil license not preserved verbatim'
    per_verse = [dict(sura=s, aya=a, unicode_codepoints=len(text),
                      sha256_utf8=digest(text.encode('utf-8')))
                 for s,a,text in xml_verses]
    per_basmala = [dict(sura=s, sha256_utf8=digest(text.encode('utf-8')))
                   for s,text in basmalas.items()]
    result = dict(status='PASS', suras=114, verse_records=6236, separate_opening_basmalas=112,
                  txt_xml_record_differences=0, plain_numbered_record_differences=0,
                  markdown_xml_verse_differences=0, markdown_xml_basmala_differences=0,
                  markdown_reconstructed_txt_record_differences=0,
                  copied_txt_byte_differences=0, copied_xml_byte_differences=0,
                  unicode_normalization_applied=False, ocr_used=False,
                  scope='Exact comparison with saved Tanzil source exports, not an independent scholarly review of the PDF.',
                  verse_fingerprints=per_verse, opening_basmala_fingerprints=per_basmala)
    if write_report:
        (REVIEW / 'text-integrity.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if not k.endswith('fingerprints')}, ensure_ascii=False, indent=2))
    return result

def prepare():
    DATA.mkdir(exist_ok=True)
    REVIEW.mkdir(exist_ok=True)
    shutil.copyfile(SOURCE / 'quran-uthmani-numbered.txt', DATA / 'quran-hafs-uthmani.txt')
    shutil.copyfile(SOURCE / 'quran-uthmani.xml', DATA / 'quran-hafs-uthmani.xml')
    raw, _ = source_records()
    raw_text = raw.decode('utf-8')
    license_block = '# PLEASE DO NOT REMOVE OR CHANGE THIS COPYRIGHT BLOCK' + raw_text.split('# PLEASE DO NOT REMOVE OR CHANGE THIS COPYRIGHT BLOCK', 1)[1]
    lines = [
        '# القرآن الكريم — رواية حفص عن عاصم', '',
        'المصدر النصي: [مشروع تنزيل](https://tanzil.net/) — Uthmani, Version 1.1.', '',
        'هذه نسخة عرض Markdown مشتقة محليًا من XML المصدر. نُقلت قيم النص حرفيًا دون تطبيع Unicode أو تغيير الحركات والعلامات.', '',
        'عناوين السور ومراجع الآيات وعبارة «بسملة افتتاح السورة» عناصر تنظيمية وليست من نص الآيات. البسملات المفصولة هنا من حقل bismillah في XML المصدر؛ بسملة الفاتحة هي الآية 1:1، ولا توجد بسملة افتتاح للتوبة.', '',
        'العرض الصحيح للرسم والعلامات يعتمد على الخط ومحرك العرض؛ المصحف المصور هو المرجع البصري. راجع ../review/REVIEW-AR.md لمعرفة نطاق التحقق وحدوده.', '',
    ]
    for chapter in ET.parse(SOURCE / 'quran-uthmani.xml').getroot():
        s = int(chapter.attrib['index'])
        lines += [f"## {s} — سورة {chapter.attrib['name']}", '']
        for aya in chapter:
            a = int(aya.attrib['index'])
            if 'bismillah' in aya.attrib:
                lines += ['بسملة افتتاح السورة:', '', f'<!-- bismillah:{s} -->', aya.attrib['bismillah'], '']
            lines += [f'### {s}:{a}', '', aya.attrib['text'], '']
    lines += ['## إشعار المصدر وشروط الاستخدام', '', '```text', license_block, '```', '']
    (DATA / 'quran-hafs-uthmani.md').write_bytes('\n'.join(lines).encode('utf-8'))
    verify_text()

if __name__ == '__main__':
    prepare()
