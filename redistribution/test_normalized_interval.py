"""Direct half-space supports in physical coordinates, without reparameterizing."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from normalized_interval import corrected


def support(x,y,hours,domain,total):
    # On a sign cell all supports use the same positive affine denominator.
    # Enumerate signs for small cases and intersect the induced half-lines.
    result=[]
    for flags in product((False,True),repeat=len(hours)):
        lo,hi=map(F,domain)
        raw=[(p,a) if bit else (0,0) for (p,a,r),bit in zip(hours,flags)]
        sb=sum(p for p,a in raw)
        sm=sum(a for p,a in raw)
        if not sb and not sm:continue
        tests=[(p,a) if bit else (-p,-a) for (p,a,r),bit in zip(hours,flags)]
        stocks=[(x*sb,x*sm)]
        charges=[]
        for i,((p,a,r),(b,m)) in enumerate(zip(hours,raw)):
            # Each step contributes three types of limiting branches.
            candidates=[(F('59.4')*sb*r,F('59.4')*sm*r)]
            for k,j in stocks:
                candidates.append(((k+total*b)*r,(j+total*m)*r))
                candidates.append(((k+10*sb)*r,(j+10*sm)*r))
            stocks=candidates
            weight=F(1)/r-int(i<len(hours)-1)
            charges.append([(k*weight,j*weight) for k,j in stocks])
        tests.extend((k-50*sb,j-50*sm) for k,j in stocks)
        for row in product(*charges):
            h=5-y-total-x
            tests.append((h*sb+sum(k for k,j in row),h*sm+sum(j for k,j in row)))
        for k,j in tests:
            if j>0:lo=max(lo,-F(k)/j)
            elif j<0:hi=min(hi,-F(k)/j)
            elif k<0:break
        else:
            if lo<=hi:
                assert min(sb+sm*lo,sb+sm*hi)>0
                result.append((lo,hi))
    merged=[]
    for lo,hi in sorted(result):
        if merged and merged[-1][1]>=lo:
            merged[-1]=(merged[-1][0],max(hi,merged[-1][1]))
        else:
            merged.append((lo,hi))
    return tuple(merged)


def verify(x,y,hours,domain,d):
    result=corrected(x,y,hours,domain,d)
    assert result==support(x,y,hours,domain,d)
    return result


if __name__=='__main__':
    assert __debug__
    r=F(50,51)
    for e in (F(1),F(1,1000)):
        d=15+e
        h=((0,-1,r),(d,0,r),(0,1,r))
        q=d*e/15
        assert verify(43,0,h,(-2*e,2*e),d)==((-2*e,-q),(q,2*e))
        assert verify(43,0,h,(0,0),d)==()
        assert verify(43,0,h,(-q,q),d)==((-q,-q),(q,q))
    arc=((8,12,r),(2,-2,r))
    reverse=((20,-12,r),(0,2,r))
    assert verify(42,5,arc,(0,1),10)==((0,F(1,3)),)
    assert verify(42,5,reverse,(0,1),10)==((F(2,3),1),)
    for x in (36,42,55):
        for y in (0,5):
            verify(x,y,((10,1,F(1)),(1,-2,r),(6,1,F(9,10))),(-2,2),17)
    try:corrected(42,0,((0,1,r),(0,-1,r)),(-1,1),10)
    except ValueError:pass
    else:raise AssertionError('interior zero denominator silently accepted')
    print('PASS normalized inversions and independent affine supports, gaps, singletons and undefined center')
