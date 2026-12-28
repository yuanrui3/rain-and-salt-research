"""A known patch constrains two gains. It need not equate them."""
from fractions import Fraction as F
from itertools import product
from ring_codes import L,U,FREE,FIXED,rounded,code
from audit_ring_codes import upper


def shared(a,b,m):
    # A common gain has to advance until the darker upper reading
    # catches the brighter lower code at every disputed coordinate.
    g,hi = FREE
    assert len(a)==len(b)>0 and min(a+b)>0 and max(a+b)*hi*U<1
    rows = [(max(x,y)*L,min(x,y)*U) for x,y in zip(a,b)]
    active = [(x,y) for x,y in rows if x>y]
    if any(m*g*(x-y)>=1 for x,y in active):
        return None
    for _ in range(2+len(active)*m):
        next_g = g
        for x,y in active:
            c = code(g*x,m)
            if c>code(g*y,m):
                next_g = max(next_g,F(2*c-1,2*m)/y)
        if next_g>hi:
            return None
        if next_g==g:
            for x,y in zip(a,b):
                c = code(g*L*max(x,y),m)
                for z in (x,y):
                    v = max(g*L*z,F(2*c-1,2*m))
                    assert g*L*z<=v<=g*U*z and code(v,m)==c
            return g
        g = next_g
    raise AssertionError('no progress')


def scan(a,b,m):
    lo,hi = FREE
    edges = {lo,hi}
    for x,e,i in product(a+b,(L,U),range(m)):
        g = F(2*i+1,2*m)/(x*e)
        if lo<=g<=hi:
            edges.add(g)
    # At every jump the new code already applies.
    for g in sorted(edges):
        if all(max(code(x*g*L,m),code(y*g*L,m))<=
               min(code(x*g*U,m),code(y*g*U,m)) for x,y in zip(a,b)):
            return g
    return None


def controls():
    low = F(1,2)/(FREE[1]*U)
    high = F(3,4)
    assert shared((low,),(high,),1)==FREE[1]
    samples = [low,high,F(1,6),F(1,2),F(5,6),F(50,99),F(50,101)]
    for x,y,m in product(samples,samples,(1,3,7)):
        for a,b in [((x,),(y,)),((x,y),(y,x)),((x,low),(y,high))]:
            assert shared(a,b,m)==scan(a,b,m)


def main():
    from ring_order import panels
    data = panels()
    keys = [(a,b) for a in data if a.startswith('AB')
            for b in data if b.startswith('BA')]
    dim,bright = (F(1,8),),(F(4,5),)
    print('lamps bits regime matches/36 first')
    for n in (4,5):
        raw = {k:tuple(map(F,v[:,:n].ravel().tolist())) for k,v in data.items()}
        for bits in (8,10,12):
            m = 2**bits-1
            sets = []
            for name,patch in [('none',()),('dim',dim),('bright',bright),
                               ('both',dim+bright),('shared',())]:
                found = []
                for a,b in keys:
                    x,y = raw[a]+patch,raw[b]+patch
                    if name=='shared':
                        g = shared(x,y,m)
                        assert g is not None or rounded(x,y,m,FIXED) is None
                        if g is not None:
                            assert rounded(x+dim+bright,y+dim+bright,m,(g,g))==(g,g)
                    else:
                        g = rounded(x,y,m,FREE)
                        assert (g is not None)==upper(x,y,m,FREE)
                    if g is not None:
                        found.append((a,b))
                print(n,bits,name,len(found),'/'.join(found[0]) if found else '-')
                sets.append(set(found))
            none,d,h,both,same = sets
            assert same<=both<=d<=none and both<=h<=none


if __name__=='__main__':
    controls()
    main()
