"""Independent-renderer comparison of eight source/output page pairs."""
from pathlib import Path
import concurrent.futures
import hashlib
import json
import shutil
import subprocess
import zipfile
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
TEMP = ROOT / 'tmp/pdfs/poppler'
TEMP.mkdir(parents=True, exist_ok=True)
RENDER = shutil.which('pdftoppm')
assert RENDER, 'Poppler pdftoppm is required'
PAGES = [1, 2, 50, 151, 187, 293, 482, 604]
ZIP = ROOT / 'sources/kfgqpc/1441-mushaf-hafs-ai.zip'
PDF = ROOT / 'output/pdf/Quran-Hafs-Madinah-604-pages.pdf'
with zipfile.ZipFile(ZIP) as archive:
    for n in PAGES:
        (TEMP / f'source-{n:03}.pdf').write_bytes(archive.read(f'1441-mushaf-hafs-ai/{n:03}___Hafs39__DM.ai'))

def verify(n):
    for label, pdf, page in [('source',TEMP / f'source-{n:03}.pdf',1), ('output',PDF,n)]:
        p = subprocess.run([RENDER,'-f',str(page),'-l',str(page),'-singlefile','-r','96','-png',str(pdf),str(TEMP/f'{label}-{n:03}')],capture_output=True,timeout=120)
        assert p.returncode == 0, p.stderr.decode(errors='replace')
    a = Image.open(TEMP/f'source-{n:03}.png').convert('RGB')
    b = Image.open(TEMP/f'output-{n:03}.png').convert('RGB')
    assert a.size == b.size and ImageChops.difference(a,b).getbbox() is None, f'Poppler mismatch page {n}'
    print(f'PASS independent Poppler comparison: page {n}',flush=True)
    return dict(page=n, dpi=96, width=a.width,height=a.height,pixel_differences=0,
                source_pixel_sha256=hashlib.sha256(a.tobytes()).hexdigest(),
                output_pixel_sha256=hashlib.sha256(b.tobytes()).hexdigest())

if __name__ == '__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(verify,PAGES))
    v=subprocess.run([RENDER,'-v'],capture_output=True,text=True).stderr.strip()
    report=dict(status='PASS',renderer=v,scope='Eight sampled page pairs, independent of the full MuPDF comparison.',results=results)
    (ROOT/'review/pdf-secondary-renderer.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
