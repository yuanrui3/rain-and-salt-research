"""Retrospective consistency check from the printed weather archive only."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path


def read(text):
    lines = [line.split() for line in text.splitlines()]
    columns, = [r for r in lines if r[:3]==['errors','method','time']]
    assert ['pairs','164','folds'] == lines[0][:3]
    assert ['modes','method','channel','B','H','S','I','drift'] in lines
    for channel in ('ice','rough','normal'):
        arms = []
        loose = []
        for method in ('main','both'):
            row, = [r for r in lines if r[:3]==['modes',method,channel]]
            average, = [r for r in lines if r[:3]==['errors',method,'average']]
            values = [average[columns.index(channel+'_order')],row[4],row[6],row[7]]
            assert all(len(v.split('.')[1])==11 and F(v)>0 for v in values)
            radius = F(1,2*10**11)
            assert abs(4*F(values[2])-F(values[3]))<=5*radius
            bounds = [(F(v)-radius,F(v)+radius) for v in values]
            loose.append([8*(h*h+i*i) for h,i in product(*bounds[1:3])])
            # The drift and interaction summarize the same underlying norm.
            lo = max(4*bounds[2][0], bounds[3][0])
            hi = min(4*bounds[2][1], bounds[3][1])
            assert lo<=hi
            arms.append([(m,h,d/4,d) for m,h,d in product(*bounds[:2],(lo,hi))])
        if channel=='rough':
            candidates = [(b-a)*10**9 for a,b in product(*loose)]
            assert min(candidates)<F('-41.515')<max(candidates)
        changes = set()
        for (m,h,i,d),(a,b,c,f) in product(*arms):
            x = 8*(b*b+c*c-h*h-i*i)
            y = 8*(h*h-i*i-b*b+c*c)
            assert x+y==16*(c*c-i*i)
            assert x+y==f*f-d*d
            z = x+y
            changes.add((a>m,x>0,y>0,z>0))
            assert a!=m and x*y*z!=0
            yield channel, a-m, x, y, z
        assert len(changes)==1


def check(text,note):
    names = dict(ice='Thickness',rough='Roughness',normal='Normal')
    rows = list(read(text))
    for key,name in names.items():
        line, = [s for s in note.splitlines() if s.startswith('| '+name+' |')]
        label, *values = [v.strip().replace('−','-') for v in line.split('|')[2:-1]]
        assert len(values)==3
        subset = [row for row in rows if row[0]==key]
        assert len(subset)==64
        for _,distance,x,y,z in subset:
            assert label==('Higher' if distance>0 else 'Lower')
            for value,term in zip(values,(x,y,z),strict=True):
                assert abs(F(value)-term*10**9)<F(1,20)
        if key=='rough':
            terms = [row[2]*10**9 for row in subset]
            assert F('-41.515')<min(terms)<=max(terms)<F('-41.514')


def test():
    # Signed errors in two schedules. Unequal norms are allowed.
    for a,b,c,d in product(range(-2,3),repeat=4):
        h2 = F((a+c)**2+(b+d)**2,16)
        i2 = F((c-a)**2+(d-b)**2,16)
        assert 4*(h2+i2)==F(a*a+b*b+c*c+d*d,2)
        assert 4*(h2-i2)==a*c+b*d
        assert 16*i2==(a-c)**2+(b-d)**2


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
    root = Path(__file__).parent
    check((root.parent/'penalties/weather.txt').read_text(),(root/'Alignment.md').read_text())
    print('PASS weather contrasts, pooled cancellation and independent printed drift')
