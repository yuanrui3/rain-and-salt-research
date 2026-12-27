"""All possible known-pair responses away from depth clipping."""
from pathlib import Path
from statistics import median
from itertools import combinations
import sys


def partitions(values):
    edges=tuple(y-x for x,y in zip(values,values[1:]))
    assert len(edges)==255
    for h in range(17):
        yield [edges[i-h:i+h+1] for i in range(111,144)]


def tables(root):
    sys.path[:0]=[str(root/'scope'),str(root/'contact')]
    from material_bound import decode
    from shaded_score import quantize
    for mode in ('neural','analytic','base'):
        fields=decode(mode)
        assert fields.shape==(16,256)
        for bits in (8,12):
            rows=[tuple(quantize(x,bits)[0] for x in row) for row in fields]
            yield mode,bits,fields,rows


def witness(values):
    for i,j in combinations(range(111,144),2):
        def gap(k):
            return values[k+1]-values[k]
        if gap(i)==gap(j):
            for h in range(1,17):
                for d in (-h,h):
                    if gap(i+d)!=gap(j+d):
                        return i,j,gap(i),d,gap(i+d),gap(j+d)


def summary(rows):
    counts=[[len(set(p)) for p in partitions(row)] for row in rows]
    for row in counts:
        assert row==sorted(row)
    for h in (0,4,5,16):
        col=[r[h] for r in counts]
        yield h,min(col),median(col),max(col),col.count(33)


def first(values):
    return next((h for h,p in enumerate(partitions(values)) if len(set(p))==33),None)


if __name__=='__main__':
    for mode,bits,_,rows in tables(Path(__file__).resolve().parents[1]):
        print(mode,bits,list(summary(rows)),[first(row) for row in rows],witness(rows[0]))
