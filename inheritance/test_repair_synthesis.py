"""Original solver call sequence and rational reduction on binary states."""
from fractions import Fraction as Q
from math import fsum
import numpy as np
import repair_synthesis as rs
from replay_paths import collect
from shelter import check as surface

TOL = Q(1,10**9)


def verify(z,e,f,c,target,paths,data):
    _,_,records,_,ends,_ = collect(surface,rs.er.rollout.advance,z,e,f,c)
    def same(x,y):
        np.testing.assert_allclose(x,y,atol=1e-10,rtol=0,equal_nan=False)
    reference = ends['FF','target']
    same(reference,target)
    def contrast(x,i):
        return Q(max(-float(x[i,0]),0.))-Q(max(-float(x[i+1,0]),0.))
    errors = {}
    for name,m in [('CC',0),('CF',8),('FC',7)]:
        rows = []
        for j,timing in enumerate(('early','late')):
            y = ends[name,timing]
            same(y,paths[m][j])
            rows.append([abs(contrast(y,i)-contrast(reference,i)) for i in range(0,328,2)])
        rows.append([(a+b)/2 for a,b in zip(*rows,strict=True)])
        assert np.max(abs(np.asarray(rows,float)-data[name]))<1e-12
        errors[name] = rows
    for name in ('CC','CF'):
        for j in range(3):
            v = [x-y for x,y in zip(errors[name][j],errors['FC'][j],strict=True)]
            approx = data[name][j]-data['FC'][j]
            values = rs.minima(approx)
            total = sum(v)
            retained = []
            for i,value in enumerate(sorted(v,reverse=True)):
                retained.append(total/(164-i))
                total -= value
            assert total==0
            for x,y in zip(values,retained,strict=True):
                assert abs(float(y)-x)<1e-12
                assert (x>rs.EPS,x< -rs.EPS)==(y>TOL,y< -TOL)
            assert rs.thresholds(values)==tuple(next((i for i,y in enumerate(retained)
                if rule(y)),None) for rule in (lambda a:a<=TOL,lambda a:a< -TOL))
            if name=='CF' and j<2:
                winners = [x for x in v if x>TOL]
                largest = []
                rest = winners.copy()
                for _ in range(5):
                    largest.append(max(rest))
                    rest.remove(largest[-1])
                ratio = sum(largest)/sum(winners)
                pos = [x for x in approx if x>rs.EPS]
                assert len(pos)==len(winners) and ratio<Q(1,2)
                assert abs(float(ratio)-fsum(sorted(pos)[-5:])/fsum(pos))<1e-12


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from contextlib import redirect_stdout
    from io import StringIO
    out = StringIO()
    with redirect_stdout(out):
        rs.run(verify)
    report = (rs.BASE/'RepairSynthesis.md').read_text()
    lines = out.getvalue().splitlines()
    assert len(lines)==24
    for line in lines:
        f,c,time,name,end,flip,margin,share=line.split()
        tag=('Continuous' if f=='0' else f+' s')+' / '+('1 h' if c=='3600' else '60 s')
        row = [tag,time,name,end,'Never' if flip=='None' else flip,format(float(margin),'.6f'),
               '—' if share=='-' else format(float(share),'.3f')+'%']
        assert report.splitlines().count('| '+' | '.join(row)+' |')==1
        if c=='3600':
            assert (end,flip)==(('52','None') if name=='CC' else ('43','43'))
        else:
            assert end==flip==('27' if name=='CC' else '42')
    assert 'any 42 of 164 storm pairs' in report
    assert 'largest one-minute share was 44.652%' in report
    for article in ('article/ShortPaper.md','PAPER.md'):
        text = (rs.BASE.parent/article).read_text()
        assert 'inheritance/RepairSynthesis.md)' in text
        assert 'inheritance/EventInfluence.md)' in text
        assert 'any 42 omissions' in text and 'one omission' in text
    print(out.getvalue(),end='')
