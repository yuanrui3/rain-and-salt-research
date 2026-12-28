"""Uniform symbolic limit check for a neighborhood of pulse times."""
from delayed_grid import F,exponential,symbol

A,B,D = F(6343,8500),F(41652,104650),F(4,5)
AGE = 1/(15*A)


def limits(t,pulse):
    u = (t-pulse)/3600
    assert u>0
    return tuple(symbol(A,D,u,v) for v in (AGE,F(0)))


def critical(pulse):
    x = B*(pulse/3600-AGE)
    assert x>0
    lo,hi = [A*(v-1)/B for v in exponential(x)]
    assert 0<lo<=hi<1
    return lo,hi


def audit():
    center = F(1800)
    pairs = {t:limits(t,center) for t in range(1810,7201,10)}
    assert all(None not in pair for pair in pairs.values())
    keep = {t:pair for t,pair in pairs.items() if pair[0]!=pair[1]}
    assert len(keep)==351 and min(keep)==2710
    print('different',len(keep))
    passed = []
    for k in range(10):
        radius = F(1,10**k)
        early,late = center-radius,center+radius
        low,high = critical(early),critical(late)
        assert low[1]<high[0]
        retained = unresolved = 0
        for t,base in keep.items():
            assert t>late
            left,right = limits(t,early),limits(t,late)
            if None in left or None in right:
                unresolved += 1
                continue
            for i in (0,1):
                assert all(x>=y>=z for x,y,z in zip(left[i],base[i],right[i]))
            retained += left==base==right
        print('radius',k,retained,unresolved)
        if retained==len(keep):
            passed.append((k,low[1],high[0]))
    k,l,h = passed[0]
    print('largest tested',k,'heat span lower %.12e'%float(h-l))


if __name__=='__main__':
    audit()
