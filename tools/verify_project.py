"""Read-only local audit against the frozen delivery fingerprints and reports."""
from pathlib import Path
import hashlib
import json
import re
from prepare_text import verify_text

ROOT = Path(__file__).resolve().parents[1]

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def verify():
    checksum_lines=(ROOT/'review/checksums.sha256').read_text(encoding='utf-8').splitlines()
    assert checksum_lines, 'Missing frozen fingerprints'
    checked=0
    for line in checksum_lines:
        expected,rel=line.split('  ',1)
        path=(ROOT/rel).resolve()
        assert path.is_relative_to(ROOT.resolve()), 'Invalid path in checksum manifest'
        assert path.is_file() and sha(path)==expected, f'File changed or missing: {rel}'
        checked+=1
    manifest=json.loads((ROOT/'sources/download-manifest.json').read_text(encoding='utf-8'))
    for item in manifest:
        p=ROOT/item['path']
        assert p.stat().st_size==item['size_bytes'] and sha(p)==item['sha256'], item['path']
    expected='c2fa8d93a7c4f689b58eb32756e1ae56cd1b7ce4826f63e09723be8b092224fb'
    assert sha(ROOT/'sources/kfgqpc/1441-mushaf-hafs-ai.zip')==expected
    assert expected.upper() in (ROOT/'sources/kfgqpc/mushaf-printing.html').read_text(encoding='utf-8')
    current=verify_text(write_report=False)
    assert current==json.loads((ROOT/'review/text-integrity.json').read_text(encoding='utf-8'))
    pdf=json.loads((ROOT/'review/pdf-integrity.json').read_text(encoding='utf-8'))
    assert pdf['status']=='PASS' and pdf['output_pages']==604 and len(pdf['page_results'])==604
    assert pdf['pdf_sha256']==sha(ROOT/'output/pdf/Quran-Hafs-Madinah-604-pages.pdf')
    assert pdf['publisher_zip_sha256']==expected
    for i,page in enumerate(pdf['page_results'],1):
        assert page['page']==i and page['decoded_streams_equal'] and page['pixel_differences']==0
        assert page['original_render_sha256_144dpi']==page['output_render_sha256_144dpi']
    other=json.loads((ROOT/'review/pdf-secondary-renderer.json').read_text(encoding='utf-8'))
    assert other['status']=='PASS' and len(other['results'])==8
    for page in other['results']:
        assert page['pixel_differences']==0 and page['source_pixel_sha256']==page['output_pixel_sha256']
    online=json.loads((ROOT/'review/retrieval-check.json').read_text(encoding='utf-8'))
    assert len(online)==4 and all(item['byte_identical'] for item in online)
    for r in online:
        assert r['sha256']==sha(ROOT/r['path'])
    print(f'PASS: {checked} frozen file fingerprints; all original downloads; official publisher ZIP fingerprint; exact TXT/XML/Markdown checks; unchanged PDF and recorded full-page comparison evidence.')
    print('Scope: file integrity and exact derivation. No claim of independent scholarly certification or absolute 0% error.')

if __name__=='__main__':
    verify()
