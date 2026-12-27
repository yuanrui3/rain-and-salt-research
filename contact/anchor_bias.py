"""Separate persistent, bounded-step and independent reading errors."""
from itertools import product,combinations
from fractions import Fraction
from math import prod
from test_anchor_action import cases,independent,ACTIONS

ERRORS = (-1,0,1)


def choices(x,y):
    return [(a,b) for a,b in product(ERRORS,repeat=2) if x+a==y+b]


def cost(a,b):
    return int(a!=b),sum(abs(x-y) for x,y in zip(a,b,strict=True))


def solve(options,limit):
    frontier = {z:(0,0,(z,)) for z in options[0]}
    for row in options[1:]:
        nxt = {}
        for z in row:
            for v,(j,t,path) in frontier.items():
                if max(abs(x-y) for x,y in zip(v,z,strict=True))<=limit:
                    a,b = cost(v,z)
                    candidate = (j+a,t+b,path+(z,))
                    if z not in nxt or candidate<nxt[z]:
                        nxt[z] = candidate
        frontier = nxt
    return min(frontier.values(),default=None)


def main():
    for mode in ('neural','reference'):
        for seed,s,t,i,j,q in cases(mode):
            x = list(map(int,q[s]))+[int(q[s,i])]
            y = list(map(int,q[t]))+[int(q[t,j])]
            assert 0<min(x+y)<=max(x+y)<255
            rows = [choices(u,v) for u,v in zip(x,y,strict=True)]
            assert all(rows)
            gaps = [b-a for a,b in zip(x,y,strict=True)]
            print('case',mode,seed,s,t)
            print('gap',*gaps)
            for limit in (0,1,2):
                result = solve(rows,limit)
                if limit==0:
                    assert (result is not None)==(len(set(gaps))==1)
                    if result is None:
                        a,b = next((a,b) for a,b in combinations(range(18),2) if gaps[a]!=gaps[b])
                        print('distinguish',a,b)
                if result is None:
                    print('limit',limit,'infeasible')
                else:
                    changes,total,path = result
                    left,right = zip(*path,strict=True)
                    common = [a+b for a,b in zip(x,left,strict=True)]
                    assert common==[a+b for a,b in zip(y,right,strict=True)]
                    print('limit',limit,changes,total)
                    print('left',*left)
                    print('right',*right)
                    print('common',*common)
            for length in (1,18):
                overlap = prod(len(row) for row in rows[-length:])
                error = Fraction(overlap,2*3**length)
                print('uniform',length,overlap,error)
                u,v = independent(mode,seed,s,i),independent(mode,seed,t,j)
                for name,a,b in zip(ACTIONS,u,v,strict=True):
                    from math import dist
                    risk = [abs(a[0]-b[0]),abs(a[4]-b[4]),dist(a[1:4],b[1:4])]
                    print(name,*(f'{float(error)*r:.12e}' for r in risk))


if __name__=='__main__':
    main()
