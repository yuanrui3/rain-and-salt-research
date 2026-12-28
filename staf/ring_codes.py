"""Exact feasibility of common rounded data for two synthetic panels."""
from fractions import Fraction as F
from itertools import product

L, U = F(99,100), F(101,100)
FREE, FIXED = (F(19,20),F(21,20)), (F(1),F(1))
H = F(1,2)


def code(x,m):
    assert 0 <= x <= 1
    return int(m*x+H)


def rounded(a,b,m,bounds):
    lo,hi = bounds
    assert len(a)==len(b)>0 and min(a+b)>0 and max(a+b)*U*hi<1
    gains = (lo,lo)
    # Each required code is monotone. Equality at a lower cell edge is legal.
    for _ in range(2+len(a)*m):
        goal = [code(max(x*gains[0],y*gains[1])*L,m)
                for x,y in zip(a,b)]
        raised = tuple(max(g,max((c-H)/(m*U*x) for c,x in zip(goal,p)))
                       for g,p in zip(gains,(a,b)))
        if max(raised)>hi:
            return None
        if raised==gains:
            for g,p in zip(gains,(a,b)):
                for c,x in zip(goal,p):
                    value = max(x*g*L,(c-H)/m)
                    assert x*g*L<=value<=x*g*U and code(value,m)==c
            return gains
        gains = raised
    raise AssertionError('integer progress bound')


def continuous(a,b,bounds=None):
    ratios = [x/y for x,y in zip(a,b,strict=True)]
    r,t = max(ratios)*L/U,min(ratios)*U/L
    if bounds is None:
        return r<=t
    lo,hi = bounds
    r = max(r,lo/hi)
    if r>min(t,hi/lo):
        return None
    g,h = (lo,lo*r) if r>=1 else (lo/r,lo)
    assert lo<=min(g,h)<=max(g,h)<=hi
    for x,y in zip(a,b):
        assert L*max(x*g,y*h)<=U*min(x*g,y*h)
    return g,h


def brute(a,b,m,bounds,closed=False):
    def possible(p,codes):
        lower,upper = bounds
        for x,c in zip(p,codes):
            lower = max(lower,F(2*c-1,2*m)/(x*U))
        if lower>upper:
            return False
        edge = min(F(2*c+1,2*m)/(x*L) for x,c in zip(p,codes))
        return lower<=edge if closed else lower<edge
    return any(possible(a,c) and possible(b,c)
               for c in product(range(m+1),repeat=len(a)))


def controls():
    left,right,low,high = (F(50,99),),(F(50,101),),(F(1,4),),(F(3,4),)
    assert brute(left,low,1,FIXED,True) and not brute(left,low,1,FIXED)
    assert rounded(left,low,1,FIXED) is None
    assert rounded(right,high,1,FIXED)==FIXED
    endpoint = (H/(FREE[1]*U),)
    assert rounded(endpoint,high,1,FREE)==(FREE[1],FREE[0])
    samples = [left,right,low,high,endpoint]
    for m,box in product((1,3),(FREE,FIXED)):
        for a,b in product(samples,repeat=2):
            for x,y in ((a,b),(a+b,b+a),(a+low,b+high)):
                assert (rounded(x,y,m,box) is not None)==brute(x,y,m,box)
    assert continuous(left,right,FIXED)==FIXED
    assert continuous(low,high,FREE) is None


def main():
    from ring_order import panels,threshold
    data = panels()
    pairs = [(a,b) for a in data if a.startswith('AB')
             for b in data if b.startswith('BA')]
    assert len(pairs)==36
    results = {}
    print('lamps gain bits matches/36 first_AB first_BA gain_AB gain_BA')
    for n in (4,5):
        raw = {k:v[:,:n].ravel() for k,v in data.items()}
        exact = {k:tuple(F(float(x)) for x in v) for k,v in raw.items()}
        assert all(min(p)>0 and max(p)*U*FREE[1]<1 for p in exact.values())
        for a,b in pairs:
            assert continuous(exact[a],exact[b])==(threshold(raw[a],raw[b])<=.01)
        for label,box in [('bounded',FREE),('fixed',FIXED)]:
            for bits in (0,8,10,12):
                found = {}
                for a,b in pairs:
                    x,y = exact[a],exact[b]
                    g = (rounded(x,y,2**bits-1,box) if bits else continuous(x,y,box))
                    if g is not None:
                        found[a,b] = g
                results[n,label,bits] = set(found)
                assert results[n,label,0]<=set(found)<=results[4,label,bits]
                assert set(found)<=results[n,'bounded',bits]
                first = next(iter(found),None)
                witness = (*first,*found[first]) if first else ('-',)*4
                print(n,label,bits or 'real',len(found),*witness)


if __name__=='__main__':
    controls()
    main()
