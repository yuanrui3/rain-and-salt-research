"""Independent enumeration of reference images, including the unpaired control."""
from fractions import Fraction as F
from itertools import product
from gain_bounds import BUDGETS, GROUPS, bounds


def interaction(images):
    a,b,c,d = images
    return tuple((c[i]-d[i])-(a[i]-b[i]) for i in range(2))


def enumerate_losses(label, e):
    raw = ((1,2),(2,1),(1,2),(2,1))
    nominal = interaction(raw)
    modified = interaction((raw[0],raw[1],(F(11,10),2),raw[3]))
    pairs = []
    for factors in product((1-e,1+e), repeat=4):
        a,b,c,d = factors
        if not dict(common=a==b==c==d, history=a==c and b==d,
                    schedule=a==b and c==d, free=True)[label]:
            continue
        truth = interaction([(g*x,g*y) for g,(x,y) in zip(factors,raw,strict=True)])
        pairs.append(tuple(sum((u-v)**2 for u,v in zip(p,truth,strict=True))
                           for p in (nominal,modified)))
    together = [b-a for a,b in pairs]
    apart = [b-a for a,_ in pairs for _,b in pairs]
    return (min(together),max(together)),(min(apart),max(apart))


def check():
    assert BUDGETS == (0,F(1,100),F(1,50),F(1,20),F(1,10))
    for label,tie in dict(common=None,history=None,schedule=F(1,40),free=F(1,120)).items():
        key = GROUPS[label]
        extra = (1,) if tie is None else (tie/2,tie,2*tie,1)
        for e in dict.fromkeys(BUDGETS + extra):
            (lo,hi),(low,high) = enumerate_losses(label,e)
            assert bounds(key,e) == (lo,hi,tie)
            assert bounds(key,e,(F(1,10),0),(0,0)) == (-hi,-lo,tie)
            assert low <= lo <= hi <= high and hi > 0
            assert (lo == 0) == (tie == e)
            assert (lo < 0) == (tie is not None and e > tie)
            if e in BUDGETS:
                print(label,e,lo,hi,low,high)
    assert bounds('abcd',1,(0,0),(0,0)) == (0,0,0)
    assert bounds('abcd',1,(0,0),(20,0))[2] is None


def table():
    from pathlib import Path
    text = Path(__file__).with_name('GainBounds.md').read_text()
    rows = [r.strip('|').replace('−','-').split('|') for r in text.splitlines()
            if r.startswith('| ') and '%' in r]
    for row,e in zip(rows,BUDGETS,strict=True):
        assert row[0].strip() == f'{e*100}%'
        s,u = enumerate_losses('schedule',e)
        f,v = enumerate_losses('free',e)
        for cell,pair in zip(row[1:],(s,f,u,v),strict=True):
            assert tuple(map(int,cell.split(' to '))) == tuple(10000*x for x in pair)
        for name in ('common','history'):
            assert enumerate_losses(name,e) == ((F(1,100),)*2,)*2
        assert (u[0]<0)==(s[0]<0) and (v[0]<0)==(f[0]<0)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
    table()
