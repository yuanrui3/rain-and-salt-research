"""Verify the rounded certificates in millionths by independent inequalities."""
from decimal import Decimal as D, localcontext
from itertools import product
from pathlib import Path

ROOT = Path(__file__).parent


def check(raw,table,article):
    # All source losses have 15 significant digits. The printed zero has
    # fourteen places after the decimal. Work in millionths throughout.
    with localcontext() as ctx:
        ctx.prec = 60
        def limits(value):
            m,e = value.split('e')
            assert len(m.split('.')[1])==14
            v = D(value)*10**6
            assert v>=0
            width = D(5).scaleb(int(e)-9)+D('1e-5')+v*D('1e-9')
            return max(D(0),v-width),v+width
        rows = {}
        for line in raw.splitlines():
            if line.startswith(('errors 10 3600 normal ','errors 10 3600 rough ')):
                _,_,_,channel,path,_,_,x,y,z = line.split()
                assert x==y and D(z)==0 and (channel,path) not in rows
                rows[channel,path] = (*limits(x),limits(z)[1])
        required = set(product(('normal','rough'),('FC CC','FC CF','CC CF')))
        for line in table.splitlines()[1:]:
            channel,i,j,rs,re,rt = line.split()
            required.remove((channel,i+' '+j))
            _,high,_ = rows[channel,i]
            low,maximum,drift = rows[channel,j]
            r,end,t = map(D,(rs,re,rt))
            assert r>0 and end>0 and t<low
            for x,multiplier in [(r,1),(end,2)]:
                assert high+multiplier*x<=low-multiplier*x
                assert high+multiplier*(x+D('.001'))>low-multiplier*(x+D('.001'))
            # For b=maximum move fraction t/b toward the mean of B's schedules.
            # B's resulting loss is bounded by b-t+t*drift/(2b).
            # The weaker b-t+drift/2 suffices to put B within half the
            # path separation, which is at least b-high for each b.
            assert maximum-2*t+drift<=-high
            assert maximum-2*(t-D('.001'))+drift>-high
            assert article.count(f'| {channel} | {i} | {j} | {rs} | {re} | {rt} |')==1
        assert not required


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check(*[(ROOT/name).read_text() for name in ['results.txt','target_radius.txt','TargetRadius.md']])
    print('PASS six comparisons, 18 outward rounded bounds and article rows')
