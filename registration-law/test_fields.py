"""Check the assignment envelopes against direct interpolation and grid refinement."""
from itertools import product
from random import Random

from cells import envelopes, reflected, solve


def exact(fields,n,side):
    # Tent functions evaluate the field without selecting a quadrant.
    def values(i,j):
        return tuple(side*sum(z*max(0,n-abs(i-n*x))*max(0,n-abs(j-n*y))
                              for (x,y),z in f.items()) for f in fields)
    nodes = {(i,j):values(i,j) for i,j in product(range(-n,n+1),repeat=2)}
    result = []
    for i in range(-n,n):
        row = []
        for j in range(-n,n):
            edges = tuple(zip(*(nodes[i+x,j+y] for x,y in product((0,1),repeat=2))))
            cert = all(all(v>=0 for v in e) and sum(e)>0 for e in edges)
            poss = all(any(v>0 for v in e) for e in edges)
            row.append((int(cert),int(poss)))
        result.append(row)
    return tuple([[c[k] for c in row] for row in result] for k in (0,1))


def check_nesting(old,new):
    for source,target in zip(old[:2],new[:2],strict=True):
        for (a,b),(c,d) in zip(source,target,strict=True):
            assert a<=c<=d<=b
    assert old[2][0]<=new[2][0]<=new[2][1]<=old[2][1]


def run():
    rng = Random(915)
    num = 0
    for k in (1,2,4):
        for t in range(12):
            fields = [{p:rng.randrange(-3,4) for p in product((-1,0,1),repeat=2)}
                      for _ in range(k)]
            for side in (1,-1):
                previous = None
                for n in (1,2,4,8):
                    bounds = envelopes(fields,n,side)
                    assert bounds==exact(fields,n,side)
                    for grid in bounds:
                        mag = reflected(grid)
                        assert sum(map(sum,grid))==sum(map(sum,mag))
                        assert reflected(grid[::-1])==mag
                        assert reflected([r[::-1] for r in grid])==mag
                    answer = solve(*bounds)
                    if previous is not None:
                        check_nesting(previous,answer)
                    previous = answer
                    num += 1
    print('PASS',num,'exact sign grids, reflected masses and nested assignment bounds')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
