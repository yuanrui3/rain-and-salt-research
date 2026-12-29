"""Settling bounds for a constant signal, in byte units throughout."""
from fractions import Fraction as F
from itertools import product
from study import lights,render

COUNTS=(8,16,64)
MODES=('final','each')

def rounded(x):
    return (2*x.numerator+x.denominator)//(2*x.denominator)

def table(z,n,mode):
    if type(z) is not F or not 0<=z<=255 or type(n) is not int or n<1 or mode not in MODES:
        raise ValueError('invalid signal or cadence')
    scale=1<<n
    if mode=='each':
        m=int(z)+1
        return tuple(m+(h-m)//scale for h in range(256))
    a,b=z.numerator,z.denominator
    return tuple((2*((scale-1)*a+h*b)+scale*b)//(2*scale*b) for h in range(256))

def gap(r,n,w):
    return abs(n-r)-abs(w-r)

def possibilities(tables,shared):
    if shared:
        rows=zip(*tables)
    else:
        rows=product(*(set(t) for t in tables))
    return {gap(*row) for row in rows}

def signals():
    for tag,lamp in lights():
        yield tag,tuple(tuple(255*x for x in sample)
                        for sample in zip(*(render(lamp,m) for m in 'RNW')))

def inspect(samples,n,mode):
    fixed=sum(gap(*(rounded(x) for x in sample)) for sample in samples)
    variable=0
    sets=[{0},{0}]
    for sample in samples:
        cols=[table(x,n,mode) for x in sample]
        variable+=sum(t[0]!=t[-1] for t in cols)
        for k,shared in enumerate((True,False)):
            local=possibilities(cols,shared)
            sets[k]={x+y for x in sets[k] for y in local}
    assert sets[0]<=sets[1]
    return fixed,variable,sets

def report():
    print('mode draws variable/54 | shared: tie both opposite | independent: tie both opposite')
    for mode,n in product(MODES,COUNTS):
        rows=[(tag,*inspect(samples,n,mode)) for tag,samples in signals()]
        def stats(k):
            gs=[sets[k] for tag,fixed,var,sets in rows]
            return (sum(0 in s for s in gs),sum(min(s)<0<max(s) for s in gs),
                    sum(any(v*fixed<0 for v in sets[k]) for tag,fixed,var,sets in rows))
        print(mode,n,sum(r[2] for r in rows),'|',*stats(0),'|',*stats(1))
        for tag,fixed,var,sets in rows:
            print(' ',tag,fixed,*('%d..%d'%(min(s),max(s)) for s in sets))
if __name__=='__main__':report()
