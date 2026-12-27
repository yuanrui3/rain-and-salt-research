"""Whole-pair omission and concentration bounds from pooled scores only."""
from fractions import Fraction as F
from math import isqrt

TAU = F(1,10**9)


def certificate(n,m,b):
    """m bounds mean from below and b bounds mean square from above."""
    if m<=TAU:
        return -1
    if b<m*m:
        raise ValueError('inconsistent moments')
    # k/(n-k) times the variance must be strictly below (m-tau)^2.
    return max(k for k in range(n) if k*(b-m*m)<(n-k)*(m-TAU)**2)


def concentration(n,m,b,counts):
    lost,won,tied = counts
    if min(counts)<0 or sum(counts)!=n:
        raise ValueError('counts')
    total = n*m+(lost-tied)*TAU
    square = n*b-lost*TAU**2
    if not won or total<=0:
        return None
    if square<=0 or total**2>won*square:
        raise ValueError('invalid concentration bound')
    return total**2/square


def share(w,effective,k):
    """Upper bound on the fraction from the largest k strict winners."""
    if k>=w:
        return F(1)
    center = F(k,w)
    rad = F(k*(w-k),w)*(1/effective-F(1,w))
    scale = 10**18
    upper = F(isqrt(int(rad*scale**2))+1,scale)
    return min(F(1),center+upper)


def moments(a,s,aa,ss,cross):
    """Interval inputs for mean |A|, mean |S|, mean A², mean S², twice mean AS."""
    m = a[0]-s[1]
    absolute_lower = max(0,cross[0],-cross[1])
    b = aa[1]+ss[1]-absolute_lower
    if b<0:
        raise ValueError('invalid second moments')
    return m,b


def enclose(token,stress):
    from decimal import Decimal
    d = Decimal(token)
    u = F(d)
    r = F(10)**d.as_tuple().exponent/2
    if stress:
        r += F(1,10**11)+abs(u)*F(1,10**9)
    return u-r,u+r


def plus(*args):
    return tuple(map(sum,zip(*args,strict=True)))


def calculate(raw):
    rows = [r.split() for r in raw.splitlines()]
    def take(*key):
        prefix = list(map(str,key))
        v, = [r[len(prefix):] for r in rows if r[:len(prefix)]==prefix]
        return v
    n, = map(int,take('pairs'))
    if n!=164:
        raise ValueError('pair count')
    for fine,coarse in [(10,3600),(2,3600),(0,3600),(10,60)]:
        for j,t in enumerate(('early','late')):
            key = fine,coarse,'ice'
            counts = tuple(map(int,take('counts',*key,t)))
            for stress in (False,True):
                def interval(token):
                    return enclose(token,stress)
                p,s,i,ps,pi,si = map(interval,take('terms',*key,t))
                c = plus(p,s,i,ps,pi,si)
                cs = plus(ps,s,s,si)
                def loss(path):
                    return interval(take('errors',*key,path)[2+j])
                gain = moments(loss('CC'),loss('FC'),c,s,cs)
                advantage = moments(loss('CF'),loss('FC'),p,s,ps)
                effective = concentration(n,*advantage,counts)
                bounds = [certificate(n,*a) for a in (gain,advantage)]
                shares = [share(counts[1],effective,k) for k in (1,5)] if effective else [None,None]
                yield (fine,coarse,t,int(stress)),(*gain,*advantage,*bounds,effective,*shares)


def output(raw):
    lines = ['fine coarse time stress savings_m savings_b advantage_m advantage_b savings_k advantage_k effective top1 top5']
    for setting,values in calculate(raw):
        lines.append(' '.join('NA' if x is None else str(x) for x in (*setting,*values)))
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    from pathlib import Path
    print(output(Path(__file__).with_name('results.txt').read_text()),end='')
