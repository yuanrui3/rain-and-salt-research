"""Separate integer calculation, no aggregate projection or corner enumeration."""
from itertools import product

SCALE = 2*10**11


def units(value):
    whole,frac = value.split('.')
    assert len(frac)==11
    return 2*int(whole+frac)


def integer_limits(values):
    b,u,v,i = values
    fixed = (16*max(0,i*i-b*b),16*(i*i+min(u*u,v*v)))
    outer = (16*max(0,max(0,i-1)**2-(b+1)**2),
             16*((i+1)**2+(min(u,v)+1)**2))
    assert fixed[0]<=16*i*i<=fixed[1]
    return fixed,outer


def verify(text,result,ranges):
    raw = {}
    for line in text.splitlines():
        parts = line.split()
        if parts[:1]!=['modes'] or parts[1]=='method':
            continue
        k = parts[1],parts[2]
        assert k not in raw
        b,u,v,i,d = map(units,parts[3:])
        assert abs(4*i-d)<=6
        fixed,outer = integer_limits((b,u,v,i))
        raw[k] = ((d*d,d*d),fixed,outer)
        for pair,exact in zip(ranges[k],(fixed,outer),strict=True):
            assert tuple(x*SCALE**2 for x in pair)==exact
    assert len(raw)==27
    decisions,values = result.split('\n\n')
    seen = set()
    for line in values.splitlines()[2:]:
        channel,method,d,*limits = map(str.strip,line.strip('|').split('|'))
        key = method,channel
        assert key not in seen
        seen.add(key)
        old,*pairs = raw[key]
        assert int(d.replace('.',''))**2==old[0]*500**2
        for position,(shown,truth) in enumerate(zip(limits,sum(pairs,()),strict=True)):
            assert len(shown.split('.')[1])==14
            n = int(shown.replace('.',''))
            if position%2:
                assert (n==0 or (n-1)**2<truth*500**2) and n*n>=truth*500**2
            else:
                assert n*n<=truth*500**2<(n+1)**2
    assert seen==set(raw)
    tested = set()
    for line in decisions.splitlines()[2:]:
        c,m,*choices = map(str.strip,line.strip('|').split('|'))
        assert (c,m) not in tested
        tested.add((c,m))
        for claim,(a,b),(x,y) in zip(choices,raw['both',c],raw[m,c],strict=True):
            if max(a,x)<=min(b,y):
                expected = 'tie' if len({a,b,x,y})==1 else 'unresolved'
            else:
                expected = 'lower' if a<x else 'higher'
            assert claim==expected
    assert tested==set(product(('ice','rough','normal'),('main','scaled','coarse')))
