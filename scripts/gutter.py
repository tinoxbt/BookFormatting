#!/usr/bin/env python3
"""Inside (gutter) margin for a page count, from the printer's own band table. Nothing is built in: copy the bands from
the printer's current specification into a JSON file each time the book goes to production.

bands.json: [[min_pages, max_pages, gutter_inches], ...]   e.g. [[24, 150, 0.375], [151, 300, 0.5]]
Usage: gutter.py --bands bands.json --pages 240 [--current 0.5] [--warn-within 10]
Prints the minimum gutter, warns when the page count is near a band edge (a small change would move the book into the
next band), and exits 1 if --current is below the minimum or the page count is outside every band.
"""
import argparse, json, sys

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--bands', required=True); ap.add_argument('--pages', type=int, required=True)
    ap.add_argument('--current', type=float); ap.add_argument('--warn-within', type=int, default=10)
    a = ap.parse_args()
    bands = sorted(json.load(open(a.bands)))
    hit = [b for b in bands if b[0] <= a.pages <= b[1]]
    if not hit:
        print(f'{a.pages} pages is outside every band in {a.bands}'); sys.exit(1)
    lo, hi, g = hit[0]
    print(f'{a.pages} pages -> band {lo}-{hi}: minimum gutter {g} in')
    if hi - a.pages < a.warn_within: print(f'  note: within {hi - a.pages} pages of the next band; recheck after edits')
    if a.current is not None and a.current + 1e-9 < g:
        print(f'  FAIL: current gutter {a.current} in is below the minimum'); sys.exit(1)

if __name__ == '__main__':
    main()
