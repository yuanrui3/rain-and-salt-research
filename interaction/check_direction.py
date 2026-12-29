"""Rebuild from decimal strings as rational numbers, grouping by action first."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def sign(x, y=None):
    limit = F(1, 10**12)
    if abs(x) <= limit or (y is not None and abs(x) <= abs(x-y)):
        return '0'
    return '-' if x < 0 else '+'


def read(name):
    with (HERE.parent/name).open() as f:
        for i in range(512):
            by_order = {}
            for _ in range(2):
                row = json.loads(next(f), parse_float=F)
                assert row[:2] == [i,'train']
                blocks = row[3]
                assert blocks[0][5] != blocks[1][5]
                wet = blocks[0][5] > blocks[1][5]
                assert wet not in by_order
                by_order[wet] = row
            yield by_order[True], by_order[False]


def independent():
    counts, changes = Counter(), Counter()
    for first, second in zip(read('finer.jsonl'), read('pairs.jsonl'), strict=True):
        for a,b in zip(first,second,strict=True):
            assert a[:4] == b[:4] and a[4][1] == b[4][1]
        readings = {}
        for k,pair,index in [(2, first,0),(10,second,0),(60,second,1)]:
            (_,wp,wi),(_,cp,ci) = [row[4][index] for row in pair]
            readings[k] = (wi-wp, ci-cp, (wi-ci)-(wp-cp))
        w,c,i = [sign(a,b) for a,b in zip(readings[2], readings[10], strict=True)]
        counts['resolved',i,w+c] += 1
        labels = {k:sign(a)+sign(b) for k,(a,b,_) in readings.items()}
        for k,value in labels.items():
            counts[str(k),i,value] += 1
            changes[k] += int(value != labels[2])
    return counts, changes


def check(text):
    rows = text.splitlines()
    order = [''.join(pair) for pair in product('-0+', repeat=2)]
    assert rows[0].split() == ['rule','I',*order] and len(rows) == 15
    counts, changes = independent()
    pending = set(product(('resolved','2','10','60'), '-0+'))
    for line in rows[1:13]:
        name,i,*values = line.split()
        pending.remove((name,i))
        assert list(map(int,values)) == [counts[name,i,key] for key in order]
    assert not pending
    assert rows[-2:] == [f'changed {k} {changes[k]}' for k in (10,60)]


if __name__ == '__main__':
    check((HERE/'direction.txt').read_text())
    print('PASS rational regrouping, paired exports, all cells and sign changes')
