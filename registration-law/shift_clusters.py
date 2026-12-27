"""One fixed 32 by 8 design with arbitrary dependence within a group."""
from fractions import Fraction as F
from math import ceil
import paired_shift as s


def hinge(n,p):
    cdf = list(s.cumulative(n,p))
    den = p.denominator**n
    return min((k+40*sum(F(den-cdf[j],den) for j in range(k,n)),k) for k in range(n))


def rules():
    low,high = s.endpoints()
    for name,p,alt in [('below',1-low,F(22,25)),('above',high,F(11,25))]:
        value,k = hinge(32,p)
        yield name,p,alt,k,ceil(8*value),256-s.lower(256,1-p),32-s.lower(32,1-p)


def decide(groups):
    if len(groups)!=32 or any(len(g)!=8 for g in groups):
        raise ValueError('need 32 groups of eight')
    states = [v for g in groups for v in g]
    if not set(states)<={'yes','no','uncertain'}:
        raise ValueError('invalid indicator')
    for (name,_,_,_,cut,_,_),label in zip(rules(),('no','yes')):
        if states.count(label)>=cut:
            return name
    return 'unresolved'


def cases(p,cut,naive,single):
    return [s.power(n,n-k,1-p) for n,k in
            [(32,ceil(F(naive,8))),(32,single),(32,ceil(F(cut,8))),(256,naive),(256,cut)]]


def report():
    for name,p,alt,k,cut,naive,single in rules():
        print(name,k,cut,naive,single)
        for label,v in [('boundary',p),('alternative',alt)]:
            print(label,*(format(float(t),'.8g') for t in cases(v,cut,naive,single)))


if __name__=='__main__':
    report()
