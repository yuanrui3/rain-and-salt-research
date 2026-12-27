"""Directly search for each occupied code interval, then count rectangles by inclusion-exclusion."""
import numpy as np
from resolution import count,edge


def direct(bits):
    n=1<<bits
    t=n>>12
    keys=np.arange(65537,dtype=np.int64)
    lo=np.zeros_like(keys)
    hi=np.full_like(keys,n+1)
    while np.any(lo<hi):
        step=(lo+hi)//2
        p,r=np.divmod(step*65535,n)
        rounded=p+((2*r>n)|((2*r==n)&(p%2==1)))
        take=(rounded<keys)&(lo<hi)
        lo=np.where(take,step+1,lo)
        hi=np.where(take,hi,step)
    assert np.array_equal(lo,[edge(k,n) for k in keys])
    start=lo[:-1]
    stop=lo[1:]
    present=np.flatnonzero(stop>start)
    # Search actual largest passing source index paired with each code's end.
    maxpartner=np.searchsorted(start,np.minimum(n,stop[present]-1+t),'right')-1
    cap=max(65535//4096,int(np.max(maxpartner-present)))
    def tri(z):
        s=np.maximum(0,z)
        return s*(s+1)//2
    def excess(a,b,c,d):
        return tri(d-a-t-1)-tri(d-b-t-1)-tri(c-a-t-1)+tri(c-b-t-1)
    passed=fp=fn=mixed=forced=deferred=0
    for gap in range(cap+1):
        a,b=start[:65536-gap],stop[:65536-gap]
        c,d=start[gap:],stop[gap:]
        bad=excess(a,b,c,d)+excess(c,d,a,b)
        total=(b-a)*(d-c)
        ok=total-bad
        assert np.all(bad>=0) and np.all(ok>=0)
        weight=1 if gap==0 else 2
        passed+=weight*int(ok.sum())
        if gap*4096>65535:
            fp+=weight*int(ok.sum())
        else:
            fn+=weight*int(bad.sum())
        mask=(bad>0)&(ok>0)
        mixed+=weight*int(total[mask].sum())
        forced+=weight*int(np.minimum(ok,bad).sum())
        deferred+=weight*int(ok[mask].sum())
    return int((stop-start).sum())**2,passed,fp,fn,mixed,forced,deferred


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from pathlib import Path
    rows=[]
    for bits in range(12,25):
        observed=direct(bits)
        assert observed==count(bits),(bits,observed,count(bits))
        print('PASS',bits,*observed)
        total,passes,fp,fn,mixed,forced,deferred=observed
        assert not fn and (bits<17 or deferred==fp)
        if bits<=15:
            assert not mixed and not forced
        if bits==16:
            assert observed==(4295098369,2162449,131010,0,8,4,4)
        values=[str(bits)]+[format(v,',') for v in observed]+[format(deferred/passes,'.6%')]
        rows.append('| '+' | '.join(values)+' |')
    text=Path(__file__).with_name('Resolution.md').read_text()
    assert [s for s in text.splitlines() if s.startswith('| ') and not s.startswith('| Bits')]==rows
