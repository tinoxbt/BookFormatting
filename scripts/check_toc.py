#!/usr/bin/env python3
"""Check that TOC page numbers match where each heading actually prints. Needs pdftotext (poppler-utils).

Input TOC file (JSON): [{"text": "Heading text", "page": "iv"}, {"text": "...", "page": "17"}, ...]
Printed page labels are mapped to PDF pages with two numbers from the book itself:
  --front-start   PDF page that carries roman numeral i (usually 1: the first page of the book)
  --main-start    PDF page that carries arabic 1 (the first main-matter page)
Back matter continues the arabic numbering, so it needs no extra input.

Usage: check_toc.py BOOK.pdf TOC.json --main-start N [--front-start 1]
Exit code 1 on any mismatch or missing heading.
"""
import argparse, json, re, subprocess, sys

def roman_to_int(s):
    v = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100, 'd': 500, 'm': 1000}; t = 0
    for a, b in zip(s, s[1:] + ' '):
        t += -v[a] if b != ' ' and v[a] < v[b] else v[a]
    return t

def norm(s):
    return re.sub(r'\s+', ' ', s.replace('’', "'").replace('–', '-').replace('—', '-')).strip().lower()

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('pdf'); ap.add_argument('toc')
    ap.add_argument('--main-start', type=int, required=True); ap.add_argument('--front-start', type=int, default=1)
    a = ap.parse_args()
    pages = subprocess.run(['pdftotext', '-layout', a.pdf, '-'], capture_output=True, text=True, check=True).stdout.split('\f')
    entries = json.load(open(a.toc, encoding='utf8')); bad = []
    for e in entries:
        lab = str(e['page']).strip().lower()
        pdf = a.front_start + roman_to_int(lab) - 1 if re.fullmatch(r'[ivxlcdm]+', lab) else a.main_start + int(lab) - 1
        txt = norm(e['text'])
        if pdf < 1 or pdf > len(pages) or txt not in norm(pages[pdf - 1]):
            found = [i + 1 for i, p in enumerate(pages) if txt in norm(p)]
            bad.append(f"{e['text']!r}: TOC says {e['page']} (PDF {pdf}); text found on PDF pages {found[:5] or 'none'}")
    print(f'{len(entries)} TOC entries checked; {len(bad)} mismatches')
    for b in bad: print('  -', b)
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
