"""Finite code sets under bounded roughness error and site uncertainty."""
from itertools import combinations
import numpy as np
from shade_probe import fields,rounded,reference

PAIRS = tuple(combinations(range(17),2))


def regions():
    points = reference.POINTS
    all_ids = tuple(range(len(points)))
    local = [tuple(i for i,(u,v) in enumerate(points) if abs(x-u)+abs(y-v)<=1)
             for x,y in points]
    return {'known':[(i,) for i in all_ids],'near':local,'global':[all_ids]}


def closest(a,b):
    i = j = 0
    gap = abs(a[0]-b[0])
    while i<len(a) and j<len(b):
        gap = min(gap,abs(a[i]-b[j]))
        if a[i]<b[j]:
            i += 1
        else:
            j += 1
    return gap


def analyze(values,ids,maximum):
    levels = [sorted(set(v)) for v in zip(*(values[i] for i in ids),strict=True)]
    distances = [closest(levels[i],levels[j]) for i,j in PAIRS]
    for radius in (0,1):
        possible = [{min(maximum,max(0,x+e)) for x in row for e in range(-radius,radius+1)}
                    for row in levels]
        count = 0
        witness = None
        for (i,j),d in zip(PAIRS,distances,strict=True):
            overlap = possible[i]&possible[j]
            assert bool(overlap)==(d<=2*radius)
            if overlap:
                count += 1
                if witness is None:
                    z = min(overlap)
                    a = next(k for k in ids if abs(values[k][i]-z)<=radius)
                    b = next(k for k in ids if abs(values[k][j]-z)<=radius)
                    x,y = values[a][i],values[b][j]
                    # The shift sequence subtract 16 then add i (or j) makes a constant.
                    for k in range(17):
                        v = max(0,k-16)
                        assert values[a][v+i]+(z-x)==values[b][v+j]+(z-y)==z
                    witness = i,j,a,b,x,y,z
        yield radius,count,witness


def main():
    print('mode bits region radius passing sets collisions')
    for mode in ('neural','reference','base'):
        y,z = fields(mode)
        groups = regions()
        first = {}
        for bits in range(4,13):
            q = rounded(y,bits)[0]
            np.testing.assert_array_equal(q,rounded(z,bits)[0])
            values = q.tolist()
            for name,sets in groups.items():
                summary = [[0,0,None] for _ in range(2)]
                for center,ids in enumerate(sets):
                    for r,count,item in analyze(values,ids,(1<<bits)-1):
                        s = summary[r]
                        s[0] += count==0
                        s[1] += count
                        if item and s[2] is None:
                            s[2] = (center,*item)
                for r,(passed,count,item) in enumerate(summary):
                    print(mode,bits,name,r,passed,len(sets),count)
                    if passed==len(sets):
                        first.setdefault((name,r),bits)
                    if bits==8 and r==1:
                        print('witness',mode,name,*(item or ('none',)))
        for name in groups:
            print('minimum',mode,name,*(first.get((name,r),'-') for r in (0,1)))


if __name__=='__main__':
    main()
