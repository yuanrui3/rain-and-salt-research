"""Signs of the matching-error and temporal-change product from energy records."""
from fractions import Fraction as F
from math import isqrt
from itertools import product
from pathlib import Path

GRID = sorted(set(range(2,15))-{8})
REL = F(1,10**12)
SCALE = 10**40


def radical(x):
    p = isqrt(x.numerator*SCALE**2//x.denominator)
    assert p**2<=x*SCALE**2<(p+1)**2
    return F(p,SCALE),F(p+1,SCALE)


def limits(pairs,r=REL):
    """Independent outer enclosure of the maximum and minimum possible products."""
    a=b=c=d=F(0)
    for x,y in pairs:
        assert x>=0 and y>=0
        # Each pair supplies squared norms. A printed norm squared after
        # reading requires both relative factors, so use two for all terms.
        lo,hi=radical(x*y)
        low=(1-r)**2
        high=(1+r)**2
        a-=high*(hi+y)
        b-=low*(lo+y)
        c+=low*lo-high*y
        d+=high*hi-low*y
    assert a<=b and c<=d
    return (a,b),(c,d)


def inspect(raw,arm):
    fields={}
    for line in raw.splitlines():
        row=line.split()
        if row[0]!=arm or row[2] not in ('0','90','120') or not row[1].isdigit():
            continue
        key=int(row[1]),int(row[2]),row[3]
        assert key not in fields
        vals=tuple(map(F,row[4:]))
        assert len(vals)==6 and min(vals)>=0
        i,p,*parts=vals
        assert abs(p*p-sum(parts))<=REL*p*p
        assert abs(i*i-16*parts[-1])<=REL*i*i
        fields[key]=vals
    assert set(fields)==set(product(GRID,(0,90,120),('close','matching')))
    for k in GRID:
        assert fields[k,0,'close']==fields[k,0,'matching']
    for h in (90,120):
        for k in GRID:
            e,m=(fields[k,h,t] for t in ('close','matching'))
            if arm=='reference' and k==4 and h==120:
                excess=(e[1]**2-m[1]**2)*10**9
                gap=F(0)
                for x,y in zip(e[2:],m[2:]):
                    a,b=radical(x)
                    c,d=radical(y)
                    gap+=max(0,a-d,c-b)**2*10**9
                assert abs(excess-F('0.222117'))<F('0.0000005')
                assert gap>F('0.22267')
            cases=[[(e[1]**2,m[1]**2)],list(zip(e[2:],m[2:])),[(e[0]**2,m[0]**2)]]
            out=[]
            for j,pairs in enumerate(cases):
                lower,upper=limits(pairs)
                assert lower[1]<0
                assert upper[1]<0 or upper[0]>0
                if upper[1]<0:
                    assert stressed(pairs,F(8 if j==2 else 2,10**10))<0
                out.append(upper[1]<0)
            assert not out[0] or out[1]
            yield h,k,tuple(out)


def stressed(pairs,epsilon):
    total = F(0)
    for x,y in pairs:
        u=radical(x)[1]*(1+REL)+epsilon
        low,high=radical(y)
        a=max(0,low*(1-REL)-epsilon)
        b=high*(1+REL)+epsilon
        # Maximize v*(u-v) over the permitted matching lengths.
        v=max(a,min(u/2,b))
        total+=v*(u-v)
    return total


def test():
    assert stressed([(F(1),F(4))],F(0))<0
    assert stressed([(F(1),F(4))],F(1))>0
    assert stressed([(F(0),F(0))],F(0))>=0
    for xs in product(range(3),repeat=4):
        for ys in product(range(3),repeat=4):
            pairs=[(F(x*x),F(y*y)) for x,y in zip(xs,ys)]
            lower,upper=limits(pairs,F(0))
            lo=sum(-x*y-y*y for x,y in zip(xs,ys))
            hi=sum(x*y-y*y for x,y in zip(xs,ys))
            assert lower[0]<=lo<=lower[1] and upper[0]<=hi<=upper[1]
            assert sum(x*y for x,y in zip(xs,ys))**2<=sum(xs[i]**2 for i in range(4))*sum(y*y for y in ys)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
    root=Path(__file__).parent
    raw=(root/'window.txt').read_text()
    note=(root/'Signed.md').read_text()
    for arm in ('reference','neural'):
        rows=list(inspect(raw,arm))
        for h in (90,120):
            cells=[', '.join(str(k) for t,k,flags in rows if t==h and flags[i]) for i in range(3)]
            assert '| '+str(h)+' s | '+' | '.join(cells)+' |' in note
        assert [sum(flags[i] for h,k,flags in rows) for i in range(3)]==[3,7,14]
    print('PASS component bounds, strict signs and stress check on both materials')
