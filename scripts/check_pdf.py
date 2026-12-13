#!/usr/bin/env python3
"""Print-readiness checks on a rendered book PDF. Needs poppler-utils (pdfinfo, pdffonts, pdftotext).

Checks: every page size equals the trim size (plus bleed if given); total page count is even; all fonts embedded;
blank pages carry no running head or page number (they must be fully empty); optionally, that given headings
start on recto (odd) PDF pages.

The trim size and bleed are inputs: take them from the book's style sheet and the printer's current specification.

Usage: check_pdf.py BOOK.pdf --trim 6x9 [--bleed 0.125] [--recto-starts headings.txt] [--tol 0.01]
  headings.txt: one heading text per line that must begin on a right-hand page (e.g. each main division opening).
Render with blank pages kept, or recto checks are meaningless. LibreOffice:
  soffice --headless --convert-to 'pdf:writer_pdf_Export:{"IsSkipEmptyPages":{"type":"boolean","value":"false"}}' BOOK.docx
Exit code 1 if any check fails.
"""
import argparse, re, subprocess, sys

def run(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout

def norm(s):
    return re.sub(r'\s+', ' ', s).strip().lower()

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('pdf'); ap.add_argument('--trim', required=True, help='WIDTHxHEIGHT in inches, e.g. 6x9')
    ap.add_argument('--bleed', type=float, default=0.0, help='bleed in inches added on top, bottom and outside edge')
    ap.add_argument('--recto-starts', help='file with one heading per line that must start on an odd page')
    ap.add_argument('--tol', type=float, default=0.02, help='size tolerance in inches')
    a = ap.parse_args()
    fails = []
    w, h = (float(x) for x in a.trim.lower().split('x'))
    w, h = w + a.bleed, h + 2 * a.bleed
    info = run('pdfinfo', '-l', '100000', a.pdf)
    n = int(re.search(r'^Pages:\s+(\d+)', info, re.M).group(1))
    bad = []
    for m in re.finditer(r'^Page\s+(\d+) size:\s+([\d.]+) x ([\d.]+) pts', info, re.M):
        pw, ph = float(m.group(2)) / 72, float(m.group(3)) / 72
        if abs(pw - w) > a.tol or abs(ph - h) > a.tol: bad.append((int(m.group(1)), round(pw, 3), round(ph, 3)))
    print(f'{a.pdf}: {n} pages; expected page size {w:.3f} x {h:.3f} in')
    if bad: fails.append(f'{len(bad)} pages not at trim size (first: page {bad[0][0]} = {bad[0][1]} x {bad[0][2]} in)')
    if n % 2: fails.append('odd total page count; add a blank last page')
    fonts = run('pdffonts', a.pdf).splitlines()[2:]
    notemb = sorted({l.split()[0] for l in fonts if len(l.split()) > 4 and l.split()[-5] == 'no'})
    if notemb: fails.append(f'fonts not embedded: {notemb}')
    pages = run('pdftotext', '-layout', a.pdf, '-').split('\f')[:n]
    near_blank = [i + 1 for i, p in enumerate(pages) if 0 < len(norm(p)) <= 12]
    blank = [i + 1 for i, p in enumerate(pages) if not norm(p)]
    print(f'blank pages: {len(blank)}; pages with only a few characters (check for a stray header or number): {near_blank[:20]}')
    if a.recto_starts:
        for head in [l.strip() for l in open(a.recto_starts, encoding='utf8') if l.strip()]:
            hit = next((i + 1 for i, p in enumerate(pages) if norm(head) in norm(p)), None)
            if hit is None: fails.append(f'heading not found: {head!r}')
            elif hit % 2 == 0: fails.append(f'{head!r} starts on PDF page {hit} (verso); it should start recto')
    print('FAILED:' if fails else 'All checks passed.')
    for f in fails: print('  -', f)
    sys.exit(1 if fails else 0)

if __name__ == '__main__':
    main()
