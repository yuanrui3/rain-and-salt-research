"""One angular distribution seen under two possible detector alignments."""
from fractions import Fraction as F
from paired import BASE, cone, partners
from verify import numeric
from study import readings, classify


def endpoints(g,upper):
    rays = list(cone.cells(g) if upper else cone.rays(g))
    index = list(range(len(rays)))
    inv = partners(rays)
    left,right = ([cone.projection(view,w) for w in rays] for view in (cone.A,cone.B))
    assert max(t[1] for _,_,t in left)<min(t[0] for _,_,t in right)
    best = [F(1),F(1),F(1)]
    for k in range(cone.N+1-int(upper)):
        a = [cone.denominator(k,v[not upper],h[upper],not upper) for v,h,_ in left]
        b = [cone.denominator(k+int(upper),v[upper],h[not upper],upper) for v,h,_ in right]
        for r,perm in enumerate((index,inv)):
            for p,j in zip(a,perm):
                if b[j]*best[r].denominator>p*best[r].numerator:
                    best[r] = F(b[j],p)
        best[2] = max(best[2],F(max(b),min(a)))
    assert max(best[:2])<=best[2]
    free,x,y = numeric(g,upper)
    flip = y[:,::-1] if upper or not g else y[:,[0,*range(9,17),*range(1,9)]]
    expected = [max(1.,(z/x).max()) for z in (y,flip)]+[free]
    assert all(abs(float(r)-e)<1e-9 for r,e in zip(best,expected))
    if not g:
        assert best==[1,1,1]
    return best


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    checks = {}
    for g in cone.RADII:
        low,high = endpoints(g,False),endpoints(g,True)
        for name,l,u in zip(('aligned','half-turn','free'),low,high):
            assert 1<=l<=u
            checks[g,name] = l,u
    ratios = readings((BASE.parent/'cross-view'/'bounds.txt').read_text(encoding='ascii'))
    for key,(l,u) in checks.items():
        labels = [classify(x,1,l,u,F(1,20)) for x in ratios.values()]
        assert labels==['excluded' if 21*u<19*x else 'compatible' if 21*l>19*x
                        else 'unresolved' for x in ratios.values()]
        expected = {
            (F(41,40),'aligned'):'eeu', (F(41,40),'free'):'eeu',
            (F(41,20),'aligned'):'ccc', (F(41,20),'free'):'ccc',
            (F(41,20),'half-turn'):'eeu',
        }
        assert ''.join(s[0] for s in labels)==expected.get(key,'eee')
        print(*key,float(l),float(u),*labels)
