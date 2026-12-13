"""Assemble PDF-compatible official AI pages without rasterizing or editing them.

Verify the ZIP against the publisher's SHA-256 before reading any page. Then
compare every output page with its original at the stream and rendered levels.
"""
from pathlib import Path
import datetime
import hashlib
import io
import json
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools' / '.deps'))
import pymupdf as fitz
from PIL import Image, ImageDraw, ImageOps

ZIP = ROOT / 'sources/kfgqpc/1441-mushaf-hafs-ai.zip'
PDF = ROOT / 'output/pdf/Quran-Hafs-Madinah-604-pages.pdf'
REVIEW = ROOT / 'review'
PUBLISHER_SHA256 = 'c2fa8d93a7c4f689b58eb32756e1ae56cd1b7ce4826f63e09723be8b092224fb'

def file_hash(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def page_streams(doc, page):
    return [doc.xref_stream(x) for x in page.get_contents()]

def prepare_pdf():
    assert file_hash(ZIP) == PUBLISHER_SHA256, 'Official ZIP publisher fingerprint differs'
    page_html = (ROOT / 'sources/kfgqpc/mushaf-printing.html').read_text(encoding='utf-8')
    assert PUBLISHER_SHA256.upper() in page_html, 'Fingerprint absent from saved publisher page'
    PDF.parent.mkdir(parents=True, exist_ok=True)
    REVIEW.mkdir(exist_ok=True)
    snapshots = REVIEW / 'pdf-samples'
    snapshots.mkdir(exist_ok=True)
    with zipfile.ZipFile(ZIP) as archive:
        assert archive.testzip() is None, 'ZIP CRC check failed'
        members = sorted(n for n in archive.namelist() if n.endswith('.ai'))
        assert len(members) == 604
        page_numbers = [int(Path(n).name.split('___')[0]) for n in members]
        assert page_numbers == list(range(1, 605)), 'Missing or out-of-order original page'
        output = fitz.open()
        source_manifest = []
        imported_ocgs = []
        for i, member in enumerate(members, 1):
            b = archive.read(member)
            assert b.startswith(b'%PDF-'), 'AI page is not PDF-compatible'
            with fitz.open(stream=b, filetype='pdf') as original:
                assert original.page_count == 1 and not original.is_encrypted
                output.insert_pdf(original, from_page=0, to_page=0, links=False, annots=False)
                # insert_pdf does not retain the page transparency group. Preserve
                # the publisher's literal blend-color-space dictionary exactly.
                kind, group = original.xref_get_key(original[0].xref, 'Group')
                if kind == 'xref':
                    group = original.xref_object(int(group.split()[0]))
                if kind != 'null':
                    assert not re.search(r'\d+\s+\d+\s+R', group), 'Group needs indirect-object cloning'
                    output.xref_set_key(output[-1].xref, 'Group', group)
                # Every original Illustrator layer is enabled. Register imported
                # layer references in the output catalog so viewers retain this.
                assert all(g['on'] for g in original.get_ocgs().values())
                _, properties = output.xref_get_key(output[-1].xref, 'Resources/Properties')
                imported_ocgs += re.findall(r'\d+\s+0\s+R', properties)
            source_manifest.append(dict(page=i, archive_member=member, size_bytes=len(b),
                                        sha256=hashlib.sha256(b).hexdigest()))
            if i % 100 == 0:
                print(f'Assembled {i}/604 original pages', flush=True)
        if imported_ocgs:
            refs = ' '.join(dict.fromkeys(imported_ocgs))
            output.xref_set_key(output.pdf_catalog(), 'OCProperties',
                                f'<</OCGs [{refs}] /D <</BaseState /ON /ON [{refs}]>>>>')
        output.set_metadata(dict(title='Mushaf al-Madinah - Hafs - 604 pages',
                                 subject='Locally assembled from unmodified PDF-compatible AI pages in the official KFGQPC 1441 package',
                                 creator='Local assembly; source publisher: King Fahd Quran Printing Complex'))
        output.save(PDF, garbage=0, deflate=False)
        output.close()
        print(f'Saved PDF: {PDF.stat().st_size} bytes', flush=True)
        results = []
        thumbnails = []
        sample_pages = {1, 2, 50, 151, 187, 293, 482, 604}
        with fitz.open(PDF) as combined:
            assert combined.page_count == 604 and not combined.is_encrypted
            for i, member in enumerate(members):
                with fitz.open(stream=archive.read(member), filetype='pdf') as original:
                    source_page = original[0]
                    output_page = combined[i]
                    assert tuple(source_page.mediabox) == tuple(output_page.mediabox)
                    assert tuple(source_page.cropbox) == tuple(output_page.cropbox)
                    assert source_page.rotation == output_page.rotation
                    source_streams = page_streams(original, source_page)
                    dest_streams = page_streams(combined, output_page)
                    assert source_streams == dest_streams, f'Content stream differs: {i+1}'
                    a = source_page.get_pixmap(dpi=144, colorspace=fitz.csRGB, alpha=False)
                    b = output_page.get_pixmap(dpi=144, colorspace=fitz.csRGB, alpha=False)
                    assert (a.width, a.height, a.stride) == (b.width, b.height, b.stride)
                    ah = hashlib.sha256(a.samples).hexdigest()
                    bh = hashlib.sha256(b.samples).hexdigest()
                    assert ah == bh, f'Raster differs: {i+1}'
                    image = Image.frombytes('RGB', (b.width,b.height), b.samples)
                    assert ImageOps.grayscale(image).getextrema()[0] < 200, f'Blank output page: {i+1}'
                    thumb = ImageOps.contain(image, (115,165))
                    tile = Image.new('RGB', (125,190), 'white')
                    tile.paste(thumb, ((125-thumb.width)//2, 3))
                    ImageDraw.Draw(tile).text((8,174), str(i+1), fill='black')
                    thumbnails.append(tile)
                    if i+1 in sample_pages:
                        image.save(snapshots / f'page-{i+1:03}.png')
                    results.append(dict(page=i+1, original_member=member, decoded_streams_equal=True,
                                        original_render_sha256_144dpi=ah,
                                        output_render_sha256_144dpi=bh, pixel_differences=0,
                                        width_px=b.width, height_px=b.height))
                if (i+1) % 25 == 0:
                    print(f'Verified streams and 144-DPI pixels: {i+1}/604', flush=True)
        for n,start in enumerate(range(0,604,100),1):
            group=thumbnails[start:start+100]
            sheet=Image.new('RGB',(1250,190*((len(group)+9)//10)),'#d0d0d0')
            for j,tile in enumerate(group):
                sheet.paste(tile,((j%10)*125,(j//10)*190))
            sheet.save(REVIEW / f'contact-sheet-{n:02}.jpg', quality=90)
        report = dict(status='PASS', publisher_zip_sha256=PUBLISHER_SHA256,
                      publisher_fingerprint_matches=True, zip_crc_errors=0,
                      original_pages=604, output_pages=604, decoded_content_stream_differences=0,
                      rendered_page_differences_144dpi=0, blank_pages_detected=0,
                      pdf_sha256=file_hash(PDF), pdf_size_bytes=PDF.stat().st_size,
                      method='Lossless local PDF assembly of the PDF-compatible page content in the official AI package. No OCR, text retyping, image conversion, cropping, or page reordering.',
                      scope='Full automated comparison of every output page with the publisher package; does not establish letter-by-letter equivalence between Tanzil Unicode and this graphic mushaf.',
                      original_page_files=source_manifest, page_results=results)
        (REVIEW / 'pdf-integrity.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        print('PASS: all 604 pages have identical decoded content streams and identical 144-DPI pixels.', flush=True)

if __name__ == '__main__':
    prepare_pdf()
