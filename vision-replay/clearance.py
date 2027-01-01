"""Offline integer-time sensitivity to one uncertain independently bracketed transition."""
from fractions import Fraction as F

SECOND=10**9


def bounds(clock, left, right, end, candidate, comparator):
    """All supplied scores are aligned and complete. The caller verifies event support."""
    if (not clock or any(type(t) is not int or t<0 for t in (*clock,left,right,end))
            or any(a>=b for a,b in zip(clock,clock[1:]))
            or not left<right<=end or clock[-1]>end
            or len(clock)!=len(candidate) or len(clock)!=len(comparator)):
        raise ValueError('clock or roster')
    if any(type(p) not in (F,int) or not 0<=p<=1 for p in (*candidate,*comparator)):
        raise ValueError('missing or invalid probability')
    horizon=2*SECOND
    if end<right+horizon:
        raise ValueError('right censoring')
    # At integer c, label at t changes when c advances to t+1.
    # The open upper window edge admits t when c advances to t-horizon+1.
    starts={left+1}
    for t in clock:
        starts.update(u for u in (t+1,t-horizon+1) if left<u<=right)
    starts=sorted(starts)
    result=[]
    for c,stop in zip(starts,starts[1:]+[right+1]):
        paired=0
        count=0
        brier=F(0)
        for t,a,b in zip(clock,candidate,comparator):
            y=int(t<c)
            brier+=(a-y)**2-(b-y)**2
            if c<=t<c+horizon:
                count+=1
                paired+=int(2*a>=1)-int(2*b>=1)
        if count==0:
            raise ValueError('no recovery observation for a possible clearance')
        result.append((c,stop-1,F(paired,count),brier/len(clock)))
    return tuple(result)
