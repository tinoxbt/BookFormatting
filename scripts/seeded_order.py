#!/usr/bin/env python3
"""Deterministic answer-option ordering and answer-key balancing for question books.

Each question's option order comes from a seed made of the book seed and the question's own id, so it never changes
when other questions are added, removed or reordered. Options whose text starts with a number or date are kept in
ascending order instead of shuffled.

For a test with a balance rule (each letter between --min and --max times, longest run of one letter at most
--max-run, in the given question order), draws 0, 1, 2, ... are tried in turn and the first draw that meets the rule
is used. Record the draw number; rebuilding with the same seed, order and rule gives the same result.

Input JSON: [{"id": "Q-017", "key": "correct option text", "distractors": ["...", "..."]}, ...] (in printed order)
Usage: seeded_order.py ITEMS.json --seed BOOKSEED [--balance --min 10 --max 14 --max-run 3] > built.json
"""
import argparse, json, random, re, sys

def numeric(s):
    m = re.match(r'\s*\$?([\d,]+(?:\.\d+)?)', s)
    return float(m.group(1).replace(',', '')) if m else None

def order(item, seed, draw):
    opts = [item['key']] + list(item['distractors'])
    nums = [numeric(o) for o in opts]
    if all(n is not None for n in nums):
        opts = [o for _, o in sorted(zip(nums, opts))]           # ascending, not shuffled
    else:
        rnd = random.Random(f'{seed}-{item["id"]}' if draw == 0 else f'{seed}-r{draw}-{item["id"]}')
        rnd.shuffle(opts)
    letters = [chr(65 + i) for i in range(len(opts))]
    return {'id': item['id'], 'options': dict(zip(letters, opts)), 'key': letters[opts.index(item['key'])]}

def ok(built, lo, hi, max_run):
    keys = ''.join(b['key'] for b in built)
    counts = {L: keys.count(L) for L in sorted(set(b2 for b in built for b2 in b['options']))}
    longest = max(len(m.group()) for m in re.finditer(r'(.)\1*', keys)) if keys else 0
    return all(lo <= c <= hi for c in counts.values()) and longest <= max_run, counts, longest

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('items'); ap.add_argument('--seed', required=True)
    ap.add_argument('--balance', action='store_true'); ap.add_argument('--min', type=int); ap.add_argument('--max', type=int)
    ap.add_argument('--max-run', type=int); ap.add_argument('--max-draws', type=int, default=10000)
    a = ap.parse_args()
    items = json.load(open(a.items, encoding='utf8'))
    draw = 0
    while True:
        built = [order(it, a.seed, draw) for it in items]
        if not a.balance: break
        good, counts, longest = ok(built, a.min, a.max, a.max_run)
        if good: break
        draw += 1
        if draw > a.max_draws: sys.exit(f'no draw met the rule within {a.max_draws} tries; loosen the rule')
    meta = {'seed': a.seed, 'draw': draw}
    if a.balance: meta.update(rule={'min': a.min, 'max': a.max, 'max_run': a.max_run}, counts=counts, longest_run=longest)
    print(json.dumps({'meta': meta, 'items': built}, indent=1, ensure_ascii=False))
    print(f'draw {draw}' + (f'; counts {counts}; longest run {longest}' if a.balance else ''), file=sys.stderr)

if __name__ == '__main__':
    main()
