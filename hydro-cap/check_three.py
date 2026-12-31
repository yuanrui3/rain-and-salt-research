"""Small exact rank and rain-depth checks for the three interval measurements."""
from collections import Counter
from fractions import Fraction as F
from itertools import product, combinations_with_replacement
from pathlib import Path

WORDS = tuple(product(range(2), repeat=4))


def area(u):
    # Integral of one pulse from its left edge up to offset u from peak.
    if u <= -1:
        return F(0)
    if u >= 1:
        return F(9)
    return F(9,2)*(1+u)**2 if u <= 0 else 9-F(9,2)*(1-u)**2


def rank(axes):
    pivots = {}
    for axis in axes:
        for k in set(axis):
            row = [F(x == k) for x in axis]
            for j,base in pivots.items():
                if row[j]:
                    row = [v-row[j]*u for v,u in zip(row,base)]
            if any(row):
                j = next(i for i,v in enumerate(row) if v)
                pivots[j] = [x/row[j] for x in row]
    return len(pivots)


def check():
    assert __debug__
    classes = [[f(*x) for x in WORDS] for f in (
        lambda a,b,c,d:(a,b,c), lambda a,b,c,d:(b,c,d),
        lambda a,b,c,d:(a,b+c,d))]
    pair_ranks = [rank(pair) for pair in combinations_with_replacement(classes,2)]
    assert max(pair_ranks)==14 and rank(classes)==15
    windows = [(1,F(7,2)),(F(7,2),6),(1,F(23,4))]
    axes = []
    rows = [line.split('|') for line in Path(__file__).with_name('Window.md').read_text().splitlines()
            if line.startswith(('| 1 |','| 3 |'))]
    def law(j):
        return {tuple(map(int,r[j].strip())):int(r[1]) for r in rows}
    laws = [law(2),law(3)]
    assert [sum(m for x,m in p.items() if sum(x)==1 and x[2]+x[3]) for p in laws]==[3,4]
    for (l,r),labels,expected in zip(windows,classes,(F(9,8),F(9,8),F(63,32))):
        coeffs = [area(r-j)-area(l-j) for j in (1,3,4,6)]
        axis = [sum(a*b for a,b in zip(x,coeffs)) for x in WORDS]
        assert len(set(zip(axis,labels)))==len(set(axis))==len(set(labels))
        values = sorted(set(axis))
        assert min(b-a for a,b in zip(values,values[1:])) == expected
        hist = []
        for p in laws:
            h = Counter()
            for x,v in zip(WORDS,axis):
                h[v]+=p.get(x,0)
            hist.append(h)
        assert hist[0]==hist[1] and sum(hist[0].values())==7
        axes.append(axis)
    assert rank(axes)==15
    print('PASS pair ranks',pair_ranks,'combined 15, gaps 9/8, 9/8, 63/32 mm')


if __name__ == '__main__':
    check()
