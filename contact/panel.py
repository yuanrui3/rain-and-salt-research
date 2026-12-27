"""Smallest fixed set of sites retaining the full panel's response partition."""
from itertools import combinations
from functools import reduce
from operator import or_
from pathlib import Path
from interior import partitions,tables


def cover(cols):
    edges=list(combinations(range(33),2))
    masks=[sum(1<<k for k,(i,j) in enumerate(edges) if c[i]!=c[j]) for c in cols]
    target=reduce(or_,masks,0)
    for r in range(len(cols)+1):
        solutions=[s for s in combinations(range(len(cols)),r)
                   if reduce(or_,(masks[i] for i in s),0)==target]
        if solutions:
            return r,len(solutions),solutions[0]


def evaluate(rows):
    levels=list(zip(*(partitions(row) for row in rows)))
    sizes=[len(set(zip(*cols))) for cols in levels]
    first=next((i for i,k in enumerate(sizes) if k==33),None)
    picks={0,1,4,5,16}
    if first is not None:
        picks.add(first)
    return first,[(h,sizes[h],*cover(levels[h])) for h in sorted(picks)]


if __name__=='__main__':
    for mode,bits,_,rows in tables(Path(__file__).resolve().parents[1]):
        print(mode,bits,*evaluate(rows))
