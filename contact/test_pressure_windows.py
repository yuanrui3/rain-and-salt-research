"""Independent integer checks on invented pressure streams only."""
from itertools import product
from math import isclose
from pressure_windows import shortfall,summary,PERIODS


def oracle(values,k,p):
    windows = {}
    for tick,pressure in enumerate(values):
        if pressure is None:
            continue
        high,low = windows.setdefault((tick-p)//k,[[],[]])
        (high if pressure>1000 else low).append(abs(pressure-1000))
    return sum(min(sum(a),sum(b)) for a,b in windows.values())/10000


def check():
    cases = 0
    for length in range(1,7):
        for stream in product((None,300,1000,1400),repeat=length):
            whole = shortfall(stream,length,0)
            for k in range(1,length+2):
                for p in range(k):
                    x = shortfall(stream,k,p)
                    assert isclose(x,oracle(stream,k,p),abs_tol=1e-13)
                    assert 0<=x<=whole+1e-13
                    cases += 1
    assert cases==sum(4**n*(n+1)*(n+2)//2 for n in range(1,7))
    assert sum(PERIODS)==144
    stream = [None]*51+[2200,700,1900]+[None]*51
    results = list(summary(stream))
    assert results[0]==(1,0.,0.,0)
    for k,lo,hi,n in results[1:]:
        assert n==(1 if k=='whole' else k)
        assert max(abs(x-.03) for x in (lo,hi))<1e-13
    assert not shortfall([None,1500,None],3,0)
    assert shortfall([500,1500]*21,42,0)>1
    for args in [([],1,0),([0],1,0),([False],1,0),([float('nan')],1,0),
                 ([float('inf')],1,0),([None],0,0),([None],2,2),([None],2,-1)]:
        try:
            shortfall(*args)
        except ValueError:
            continue
        raise AssertionError(args)


if __name__=='__main__':
    check()
