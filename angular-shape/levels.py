"""Separate necessary angular tests with and without quantizer intervals."""
from decimal import Decimal as D, localcontext, ROUND_HALF_EVEN
from itertools import combinations
from shape import ZERO, ONE, NODES, SUBSETS
from test_origin import r, cardinal


def encode(v, n):
    assert ZERO < v < ONE
    lo,hi = 0,n
    while hi-lo>1:
        mid = (lo+hi)//2
        if r(mid,n) < v:
            lo = mid
        else:
            hi = mid
    relation = (v-r(lo+hi,2*n)).sign()
    return hi if relation > 0 or (relation == 0 and lo%2) else lo


def original(strict):
    return [(r(1,4)+x*(x-r(1,8)))*r(1,8)+x*x*x*x*x*x*r(strict,65536)
            for x in NODES]


def numerical(ids, derivative, codes, n, width):
    x = [1-v for v in (D(1),D('.75').sqrt(),D('.5'),D(0),
                       -D('.5'),-D('.75').sqrt(),D(-1))]
    def value(t):
        y = []
        for j,i in enumerate(ids):
            sign = (-1)**(len(ids)-1-j)
            y.append((D(codes[i])+sign*width)/(n)*(1+sign*t))
        first = []
        while len(y)>1:
            k = len(first)+1
            y = [(b-a)/(x[ids[j+k]]-x[ids[j]]) for j,(a,b) in enumerate(zip(y,y[1:]))]
            first.append(y[0])
        if derivative:
            a,b = (x[k] for k in ids[1:3])
            return first[0]-a*first[1]+a*b*first[2]
        return first[-1]
    v = value(D(0))
    return max(D(0),-v/(value(D(1))-v))


def measure(rows, derivative, codes, n, relaxed):
    scores = {}
    for ids,w in rows.items():
        values = [r(2*codes[i]+relaxed*a.sign(),2*n) for i,a in zip(ids,w)]
        terms = [a*v for a,v in zip(w,values)]
        radius = max(ZERO,-sum(terms,ZERO)/sum(map(abs,terms),ZERO))
        assert radius < ONE
        assert abs(numerical(ids,derivative,codes,n,D(relaxed)/2)-radius.decimal()) < D('1e-70')
        scores[ids] = radius
    top = max(scores.values())
    winners = tuple(k for k,t in scores.items() if t == top and t != ZERO)
    counts = tuple(sum(r(c,100) < t for t in scores.values()) for c in (1,2,5))
    return top,winners,counts


def run():
    rows = {(0,)+ids:tuple(cardinal((0,)+ids,i)[1] for i in (0,)+ids)
            for ids in combinations(range(1,7),3)}
    assert len(rows)==20 and len(SUBSETS)==120
    results = {}
    with localcontext() as c:
        c.prec = 96
        for strict in (0,1):
            for bits in (8,10,12,16):
                n = 2**bits-1
                y = original(strict)
                codes = [encode(v,n) for v in y]
                for code,v in zip(codes,y):
                    assert 0 < code < n
                    assert code == int((v.decimal()*n).to_integral_value(rounding=ROUND_HALF_EVEN))
                    assert not r(1,2*n)<abs(v-r(code,n))
                for relaxed in (0,1):
                    item = [measure(grid,j,codes,n,relaxed)
                            for j,grid in enumerate((SUBSETS,rows))]
                    if relaxed:
                        assert item[0][0] == ZERO
                    results[strict,bits,relaxed] = item
    return results


if __name__=='__main__':
    for label,pair in run().items():
        print(*label, *((f'{100*t.decimal():.6f}',w,c) for t,w,c in pair))
