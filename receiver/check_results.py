"""Recount from rational records and construct a strictly positive-width example."""
from fractions import Fraction as F
from pathlib import Path

from cone import A, B, RADII, denominator, projection, rays
from verify import numeric

HERE = Path(__file__).resolve().parent


def verify():
    table = (HERE/'results.txt').read_text(encoding='ascii').splitlines()
    assert len(table)==14
    original = (HERE.parent/'cross-view'/'bounds.txt').read_text().splitlines()[1:]
    ratios = {}
    for line in original:
        s,w,count,l,h,*pair = line.split()
        if w=='700':
            assert l==h and pair==['45','0','70','60']
            a,b = map(int,l.split('/'))
            ratios[s] = F(b+a,b-a)
    assert len(ratios)==3
    limits = {}
    for row,radius in zip(table[1:4],RADII):
        g,l,h,ray,cell = row.split()
        assert F(g)==radius
        low,high = F(l),F(h)
        assert F(1)<=low<=high
        assert (low==high==1)==(g=='0')
        if radius:
            assert ray=='0:9:11' and cell.startswith('0:')
        limits[g] = low,high
    flags = {}
    for row in table[5:]:
        g,s,left,right,*outcomes = row.split()
        assert (g,s) not in flags
        lo,hi = limits[g]
        r = ratios[s]
        # Work directly with the previous two readings normalized to B=1.
        for index,pct in enumerate((1,2,5)):
            smallest = r*(100-pct)
            largest = 100+pct
            if smallest>hi*largest:
                label = 'excluded'
            elif smallest<=largest or smallest<lo*largest:
                label = 'compatible'
            else:
                label = 'unresolved'
            assert outcomes[index]==label
        for endpoint,m,sign in ((left,hi,-1),(right,lo,1)):
            q = max(F(0),F(100)*(r-m)/(r+m))
            assert 0<=sign*(F(endpoint)-q)<F(1,10**6)
        flags[g,s] = outcomes
    assert len(flags)==9
    assert sum(x.count('unresolved') for x in flags.values())==2
    assert all(flags['41/20',s][0]=='excluded' for s in ratios)
    assert all(flags['41/20',s][2]=='compatible' for s in ratios)

    # Illustrate the 5% result with the first strictly positive grid point.
    g = F(41,20)
    samples = list(rays(g))
    av,ah,_ = projection(A,samples[9])
    bv,bh,_ = projection(B,samples[11])
    p = denominator(1,av[1],ah[0],True)
    q = denominator(1,bv[0],bh[1],False)
    m = F(q,p)
    _,a,b = numeric(g,False)
    assert abs(float(m)-b[1,11]/a[1,9])<1.e-9
    assert F(105494,100000)<m<F(105495,100000)
    assert all(19*r<21*m<21*r for r in ratios.values())
    assert max((r-m)/(r+m) for r in ratios.values())<F(4621,100000)
    return m


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print('PASS all 27 decisions and positive-width example',f'{float(verify()):.6f}')
