#!/usr/bin/env python3
"""Structural checks on a book's Word file (.docx/.docm). Standard library only.

Reports, per section: break type (odd page = starts recto), page-number format and restart, different first page,
page size and margins (incl. gutter); document settings for mirror margins and odd/even headers; and problems:
duplicate paragraph IDs, duplicate bookmark names, links/page references whose bookmark is missing, runs of empty
paragraphs used to push text to a new page.

Usage: check_docx.py BOOK.docx [--json] [--max-empty N]
Exit code 1 if any problem is found (layout facts alone never fail the check).
"""
import argparse, collections, json, re, sys, zipfile

TWIP = 1440.0  # twips per inch

def attr(xml, tag, name):
    m = re.search(r'<w:%s\b[^>]*\bw:%s="([^"]+)"' % (tag, name), xml)
    return m.group(1) if m else None

def sections(doc):
    out = []
    for i, m in enumerate(re.finditer(r'<w:sectPr\b.*?</w:sectPr>', doc, re.S), 1):
        x = m.group(0)
        pg = {k: attr(x, 'pgSz', k) for k in ('w', 'h')}
        mar = {k: attr(x, 'pgMar', k) for k in ('top', 'bottom', 'left', 'right', 'gutter')}
        inch = lambda v: round(int(v) / TWIP, 3) if v not in (None, '') else None
        out.append({
            'section': i,
            'break': attr(x, 'type', 'val') or 'nextPage',
            'starts_recto': (attr(x, 'type', 'val') == 'oddPage'),
            'page_number_format': attr(x, 'pgNumType', 'fmt') or 'decimal',
            'page_number_restart': attr(x, 'pgNumType', 'start'),
            'different_first_page': bool(re.search(r'<w:titlePg(?:\s*/>|\s+w:val="(?:1|true|on)")', x)),
            'headers': len(re.findall(r'<w:headerReference\b', x)),
            'footers': len(re.findall(r'<w:footerReference\b', x)),
            'page_in': {'w': inch(pg['w']), 'h': inch(pg['h'])},
            'margins_in': {k: inch(v) for k, v in mar.items()},
        })
    return out

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('docx'); ap.add_argument('--json', action='store_true')
    ap.add_argument('--max-empty', type=int, default=3, help='flag runs of more than N empty paragraphs (default 3)')
    a = ap.parse_args()
    z = zipfile.ZipFile(a.docx)
    doc = z.read('word/document.xml').decode('utf8')
    settings = z.read('word/settings.xml').decode('utf8') if 'word/settings.xml' in z.namelist() else ''
    rep = {'file': a.docx, 'sections': sections(doc),
           'mirror_margins': '<w:mirrorMargins' in settings,
           'odd_even_headers': '<w:evenAndOddHeaders' in settings, 'problems': []}
    P = rep['problems']
    ids = collections.Counter(re.findall(r'w14:paraId="([^"]+)"', doc))
    d = [k for k, v in ids.items() if v > 1]
    if d: P.append(f'{len(d)} duplicate paragraph IDs (e.g. {d[:3]})')
    names = collections.Counter(re.findall(r'<w:bookmarkStart\b[^>]*w:name="([^"]+)"', doc))
    d = [k for k, v in names.items() if v > 1 and k != '_GoBack']
    if d: P.append(f'{len(d)} duplicate bookmark names (e.g. {d[:3]})')
    targets = set(re.findall(r'w:anchor="([^"]+)"', doc)) | set(re.findall(r'(?:PAGEREF|REF)\s+(\S+)', doc))
    missing = sorted(t for t in targets if t not in names)
    if missing: P.append(f'{len(missing)} link/reference targets without a bookmark (e.g. {missing[:5]})')
    paras = re.findall(r'<w:p\b.*?</w:p>|<w:p\b[^>]*/>', doc, re.S)
    run = worst = 0
    for p in paras:
        empty = not re.search(r'<w:t\b[^>]*>[^<]+</w:t>', p) and '<w:drawing' not in p and '<w:sectPr' not in p \
            and 'w:type="page"' not in p
        run = run + 1 if empty else 0; worst = max(worst, run)
    if worst > a.max_empty:
        P.append(f'a run of {worst} empty paragraphs (use page/section breaks, not blank lines)')
    if a.json:
        print(json.dumps(rep, indent=1))
    else:
        print(f"{a.docx}: {len(rep['sections'])} sections | mirror margins: {rep['mirror_margins']} | "
              f"odd/even headers: {rep['odd_even_headers']}")
        for s in rep['sections']:
            m = s['margins_in']
            print(f"  §{s['section']}: break={s['break']}{' (recto)' if s['starts_recto'] else ''} "
                  f"numbers={s['page_number_format']}{'@' + s['page_number_restart'] if s['page_number_restart'] else ''} "
                  f"first-page={'diff' if s['different_first_page'] else 'same'} page={s['page_in']['w']}x{s['page_in']['h']}in "
                  f"inside/outside={m['left']}/{m['right']} gutter={m['gutter']}")
        print('PROBLEMS:' if P else 'No problems found.')
        for p in P: print('  -', p)
    sys.exit(1 if P else 0)

if __name__ == '__main__':
    main()
