"""Charge collisions only after constructing both encoders."""
import math
from pathlib import Path
import numpy as np
from recovery import tables,D
from stable_score import load,ROOT

HERE = Path(__file__).resolve().parent


def charges(rows):
    from stable_material import site_means,independent
    f = np.asarray(rows,dtype=float)
    assert f.shape==(len(rows),2,2)
    action = f[:,:,1]-f[:,:,0]
    gap = np.abs(action[:,0]-action[:,1])/2
    check = [abs(math.fsum([a,-c,-b,d]))/2 for a,b,c,d in f.reshape(-1,4)]
    np.testing.assert_allclose(gap,check,atol=1e-12,rtol=0)
    surface = site_means(f)
    np.testing.assert_allclose(surface,independent(f),atol=1e-12,rtol=0)
    return np.column_stack((gap,surface))


def bound(values,group):
    return values[sorted(group)].sum(axis=0)/len(values)


def scores(values,groups):
    rem,extra,total = [bound(values,g) for g in groups]
    np.testing.assert_allclose(rem+extra,total,atol=1e-12,rtol=0)
    return rem,extra,total


def run(nights,endpoints):
    def data(name):
        return [s.split() for s in (HERE/name).read_text().splitlines()]
    prior, = [p for p in data('changes.txt') if p[0]=='31']
    cuts,changes,groups = tables(nights,list(map(int,prior[-1].split(','))))
    fixed, = [p for p in data('phase.txt') if p[:2]==['middle','16']]
    assert changes[1]==int(fixed[4]) and sum(len(g[2]) for g in groups)==int(fixed[5])
    yield 'table',len(cuts),len(cuts)+1,len(cuts).bit_length(),16*len(cuts),','.join(map(str,cuts))
    yield 'changes',*changes
    passed = len(cuts)<=31
    for j,step in enumerate((2,10)):
        values = charges(endpoints[j])
        floor = lambda x:min(D-1,int(x*D))
        control = {i for i,(a,b) in enumerate(nights) if floor(a[j])==floor(b[j])}
        earlier, = [row for row in data('results.txt') if row[:2]==[str(step),'16']]
        assert len(control)==int(earlier[2])
        np.testing.assert_allclose(bound(values,control),list(map(float,earlier[4:7])),
                                   atol=5.01e-11,rtol=0)
        result = scores(values,groups[j])
        passed &= bool(np.all(result[2]-result[0]>1e-12))
        for name,g,row in zip(('grid','extra','fixed'),groups[j],result,strict=True):
            yield step,name,len(g),*(format(x,'.17g') for x in row)
    yield 'decision','pass' if passed else 'fail'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    for line in list(run(*load(ROOT,512))):
        print(*line)
