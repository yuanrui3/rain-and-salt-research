"""Exact minimum panels with one erased site or one substituted site."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from interior import partitions,tables

H=(0,1,4,5,16)


def separation(rows,h):
    cols=[list(partitions(r))[h] for r in rows]
    masks={}
    for i,j in combinations(range(33),2):
        mask=sum(1<<k for k,col in enumerate(cols) if col[i]!=col[j])
        if mask:
            masks.setdefault(mask,(i-16,j-16))
    return masks


def best(masks,d):
    # Satisfying an inclusion-minimal constraint also satisfies its supersets.
    minimal=[]
    for mask in sorted(masks,key=int.bit_count):
        if mask.bit_count()<d:
            return None
        if all(mask&x!=x for x in minimal):
            minimal.append(mask)
    for size in range(d,17):
        valid=[]
        for s in combinations(range(16),size):
            word=sum(1<<j for j in s)
            if all((word&mask).bit_count()>=d for mask in minimal):
                valid.append(s)
        if valid:
            return size,len(valid),valid[0]


def margin(fields,bits):
    m=2**bits-1
    return min(abs(F(float(x))*m%1-F(1,2))/m for x in fields.flat)


def measure(rows,h):
    masks=separation(rows,h)
    first=min(masks,key=int.bit_count)
    return (first.bit_count(),masks[first],best(masks,2),best(masks,3))


if __name__=='__main__':
    for mode,bits,fields,rows in tables(Path(__file__).resolve().parents[1]):
        print(mode,bits,float(margin(fields,bits)))
        for h in H:
            print(h,*measure(rows,h))
