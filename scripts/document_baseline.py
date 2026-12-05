"""Native-text and raster-OCR canary on one authored, two-page PDF only."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

PAGES = ('Fictional page one\nSite: breast', 'Fictional page two\nSize mm: 12')
DPI = 180
TOOLS = ('pdfinfo', 'pdftotext', 'pdftoppm', 'tesseract')


def fixture_pdf():
    """Generate fixed ASCII PDF objects; no input files or external fonts."""
    objects = [b'<< /Type /Catalog /Pages 2 0 R >>',
               b'<< /Type /Pages /Kids [4 0 R 6 0 R] /Count 2 >>',
               b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>']
    for i, page in enumerate(PAGES):
        stream = b'BT /F1 24 Tf 72 700 Td ' + b' 0 -40 Td '.join(
            b'(' + line.encode('ascii') + b') Tj' for line in page.splitlines()) + b' ET\n'
        objects.append(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 3 0 R >> >> /Contents {5 + i * 2} 0 R >>'.encode('ascii'))
        objects.append(f'<< /Length {len(stream)} >>\nstream\n'.encode('ascii') + stream + b'endstream')
    raw = bytearray(b'%PDF-1.4\n')
    offsets = [0]
    for i, obj in enumerate(objects, 1):
        offsets.append(len(raw))
        raw.extend(f'{i} 0 obj\n'.encode('ascii') + obj + b'\nendobj\n')
    xref = len(raw)
    raw.extend(f'xref\n0 {len(offsets)}\n0000000000 65535 f \n'.encode('ascii'))
    for offset in offsets[1:]:
        raw.extend(f'{offset:010d} 00000 n \n'.encode('ascii'))
    raw.extend(f'trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode('ascii'))
    return bytes(raw)


def normalise(text):
    return ' '.join(text.split())


def check_pages(pages):
    if [normalise(page) for page in pages] != [normalise(page) for page in PAGES]:
        raise ValueError('unexpected page count, order or content')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def command(tools, name, *args):
    return subprocess.run([tools[name], *map(str, args)], check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=30, env={'PATH': os.defpath, 'LC_ALL': 'C.UTF-8',
                                           'OMP_THREAD_LIMIT': '1'})


def run():
    tools = {name: shutil.which(name) for name in TOOLS}
    if not all(tools.values()):
        raise ValueError('native document tools unavailable')
    versions = {}
    for name in TOOLS:
        result = command(tools, name, '--version' if name == 'tesseract' else '-v')
        versions[name] = (result.stdout + result.stderr).decode('utf-8').splitlines()[0]
    langs = command(tools, 'tesseract', '--list-langs').stdout.decode('utf-8').splitlines()
    # Read the English model actually selected by the explicit tessdata path.
    match = re.fullmatch(r'List of available languages in (.+) \(\d+\):', langs[0])
    if not match or 'eng' not in langs[1:]:
        raise ValueError('English OCR asset unavailable')
    tessdata = Path(match.group(1).strip('"'))
    model_sha = digest((tessdata / 'eng.traineddata').read_bytes())
    native, ocr, page_receipts = [], [], []
    with tempfile.TemporaryDirectory(prefix='oncoreg-document-') as temp:
        root = Path(temp)
        raw = fixture_pdf()
        pdf = root / 'fictional.pdf'
        pdf.write_bytes(raw)
        info = command(tools, 'pdfinfo', pdf).stdout.decode('utf-8')
        if not re.search(r'^Pages:\s+2\s*$', info, flags=re.M):
            raise ValueError('unexpected PDF page inventory')
        for page in range(1, len(PAGES) + 1):
            text = command(tools, 'pdftotext', '-f', page, '-l', page,
                           '-layout', '-enc', 'UTF-8', '-nopgbrk', pdf, '-').stdout
            prefix = root / f'page-{page}'
            command(tools, 'pdftoppm', '-f', page, '-l', page, '-r', DPI,
                    '-gray', '-singlefile', pdf, prefix)
            raster = prefix.with_suffix('.pgm')
            raster_bytes = raster.read_bytes()
            if not raster_bytes.startswith(b'P5\n'):
                raise ValueError('unexpected raster format')
            recognised = command(tools, 'tesseract', raster, 'stdout', '--tessdata-dir',
                                 tessdata, '-l', 'eng', '--psm', '6').stdout
            native.append(text.decode('utf-8'))
            ocr.append(recognised.decode('utf-8'))
            page_receipts.append({'page': page, 'native_sha256': digest(text),
                                  'raster_sha256': digest(raster_bytes),
                                  'ocr_sha256': digest(recognised)})
        check_pages(native)
        check_pages(ocr)
        return {'schema_version': 1, 'scope': 'fixed_authored_document_canary',
                'source_sha256': digest(raw), 'tools': versions, 'dpi': DPI,
                'ocr_language': 'eng', 'ocr_model_sha256': model_sha, 'ocr_psm': 6,
                'coordinate_space': 'page-index-only', 'pages': page_receipts,
                'native_exact_after_whitespace': len(native),
                'ocr_exact_after_whitespace': len(ocr), 'result': 'pass'}


def main():
    try:
        if len(sys.argv) != 1:
            raise ValueError('no external document inputs accepted')
        receipt = run()
        if 'GITHUB_SHA' in os.environ:
            revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], timeout=10).decode('ascii').strip()
            if revision != os.environ['GITHUB_SHA']:
                raise ValueError('unexpected hosted checkout')
            receipt.update(consumer_revision=revision, run=os.environ['GITHUB_RUN_ID'],
                           attempt=os.environ['GITHUB_RUN_ATTEMPT'])
        print(json.dumps(receipt, sort_keys=True, allow_nan=False))
        return 0
    except (ValueError, OSError, IndexError, KeyError, subprocess.SubprocessError):
        print('Fixed fictional document canary failed; no result accepted.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
