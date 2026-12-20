"""Independent checks of width brackets and common witnesses from the report."""
from fractions import Fraction as F
from pathlib import Path
from isolate import poly, inside, layers, value

HERE = Path(__file__).resolve().parent
N = 1048576
KEYS = ('rough8','normal8','rough12','normal12')


def along(g,t,flat):
    # Polynomial in p of G(p,1) or G(p,p+t) using the three q columns.
    a,b,c = [list(v)+[F(0)]*(5-len(v)) for v in g]
    if flat:
        return poly(x+y+z for x,y,z in zip(a,b,c))
    return poly(a[i]+b[i]*t+c[i]*t*t
                +(b[i-1]+2*t*c[i-1] if i else 0)
                +(c[i-2] if i>=2 else 0) for i in range(5))


def positive(p,a,b):
    assert value(p,a)>0 and value(p,b)>0
    if len(p)>1 and b>a:
        assert inside(next(layers(p)),a,b)==0


def verify(text):
    rows = [s.split() for s in text.splitlines()]
    def get(*key):
        r, = [s[len(key):] for s in rows if s[:len(key)]==list(key)]
        return r

    assert len(rows)==31
    for t in ('2','14','16'):
        for channel in ('rough','normal'):
            assert get(channel+t)==['null']
    charts = {}
    brackets = {}
    for k in KEYS:
        assert get(k,'side','-1')==['full']
        assert get(k,'derivative')==['-1']
        for name in ('neural','table'):
            assert get(k,name,'omission_strict')==['True']
        g = [poly(map(F,c.split(','))) for c in get(k,'columns')]
        charts[k] = g
        assert len(g)==3 and [len(v) for v in g]==[5,3,3]
        # Negate the q derivative. For fixed p it is affine in q.
        for q in (0,1):
            positive(poly(-b-2*q*c for b,c in zip(g[1],g[2])),F(0),F(1))
        positive(along(g,F(0),False),F(0),F(1))
        lo,hi,p,q,position,gap = get(k,'side','1')
        lo,hi,p,q = int(lo),int(hi),F(p),F(q)
        assert lo+1==hi and 0<=lo<hi<=N
        brackets[k] = lo,hi
        r = F(lo,N)
        positive(along(g,r,False),F(0),1-r)
        positive(along(g,r,True),1-r,F(1))
        assert 0<=p<q<=1 and r<q-p<=F(hi,N)
        assert position==('boundary' if p==0 or q==1 else 'interior')
        assert value(along(g,q-p,False),p)==F(gap)<0

    lo,hi,p,q,location,*gaps = get('joint','side','1')
    assert (int(lo),int(hi))==max(brackets.values())
    assert location=='boundary' and F(p)==0 and F(q)==F(int(hi),N)
    for k,gap in zip(KEYS,gaps,strict=True):
        assert value(along(charts[k],F(q)-F(p),False),F(p))==F(gap)<0
    return brackets


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    raw = (HERE/'widths.txt').read_text()
    result = verify(raw)
    assert min(result,key=result.get)=='normal12'
    assert max(result,key=result.get)=='rough8'
    rows = (HERE/'ToleranceResults.md').read_text().splitlines()
    for k,(a,b) in result.items():
        name = 'Roughness' if k.startswith('rough') else 'Normal'
        sec = '8' if k.endswith('8') else '12'
        assert sum(row.startswith(f'| {sec} s | {name} | {a} | {b} |') for row in rows)==1
    for a,b in [('3007 3008','3008 3009'),('joint side 1 204851','joint side 1 204850'),
                ('interior','boundary'),('derivative -1','derivative 1'),
                ('omission_strict True','omission_strict False')]:
        assert a in raw
        try:
            verify(raw.replace(a,b,1))
        except AssertionError:
            continue
        raise AssertionError(a)
    print('PASS four threshold brackets, joint witness and five rejected alterations')
