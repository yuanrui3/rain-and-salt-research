"""Direct corner scores, disjoint certificates and exhaustive subset check."""
from itertools import product
from functools import lru_cache
import numpy as np
import shared_window as s
import window_check as scalar


@lru_cache(None)
def errors(mode,k):
    cuts = sorted({-120.,0.,*(t for t,_,_ in scalar.boundaries(k))})
    def read(t):
        return np.array([scalar.scalar_row(scalar.packed(k,i,t)/255,mode)
                         for i in range(4)])
    images = [scalar.clip(read,h,cuts) for h in (90,120)]
    t = np.array([scalar.scalar_row(.85*scalar.state(k,i,0)[1],mode) for i in range(4)])
    return images,t


def score(mode,k,x):
    images,t = errors(mode,k)
    target = (1+np.array(x)[:,None])*t
    def loss(y):
        a,b,c,d = y-target
        return np.mean(((c-d)-(a-b))**2)
    return tuple(map(loss,images))


@lru_cache(None)
def margins(mode,k,e):
    a,b = score(mode,k,[0]*4)
    assert abs(a**.5-b**.5)>1e-10
    out = {}
    for x in product((-e,e),repeat=4):
        short,long = score(mode,k,x)
        out[x] = long-short if a>b else short-long
    return out


def audit(rows,modes,e,ids,x,upper,edges,report):
    assert s.CASES==(2,4,5,6,7,9,10,11,12,13,14)
    assert len(set(ids))==len(ids)==upper and set(ids)<=set(s.CASES)
    assert len(x)==4 and max(map(abs,x))<=e
    for m in modes:
        a,b = score(m,3,[0]*4)
        assert abs(a**.5-b**.5)<=1e-10
        count = 0
        for k in s.CASES:
            r = rows[m,k]
            direct = margins(m,k,e)
            for y,value in direct.items():
                assert abs(value-(r[0]+np.dot(y,r[1:])))<=1e-17
            count += int(max(direct.values())>1e-16)
            if k in ids:
                assert direct[x]>s.HIGH
        assert count=={0:0,.0001:7,.001:11,.01:11}[e]
    for edge,(i,j,p) in edges.items():
        assert 0<=p<=1 and {i[1],j[1]}==edge and {i[0],j[0]}<=set(modes)
        for y,v in margins(*i,e).items():
            assert p*v+(1-p)*margins(*j,e)[y]<=s.LOW
    masks = [sum(1<<s.CASES.index(k) for k in edge) for edge in edges]
    assert max(mask.bit_count() for mask in range(2048)
               if all(mask & ban != ban for ban in masks))==upper
    if e==0:
        assert upper==0
        return
    # Short disjoint upper bound chosen after the exhaustive check.
    if e==.0001:
        singles = (7,11,12,13)
        pairs = [(2,4,.9,.9),(5,6,.4,.4),(9,10,.2,.2)]
    else:
        singles = ()
        pairs = [(2,4,.9185,.9184),(5,6,.42,.42),(7,9,.68,.68),
                 (10,11,.74,.736),(12,13,.74,.74)]
    covered = set(singles)
    for i,j,*weights in pairs:
        if e==.01:
            assert f'| {i} and {j} | {weights[0]} | {weights[1]} |' in report.splitlines()
        assert i!=j and not covered.intersection((i,j))
        covered.update((i,j))
        for m,p in zip(s.w.MODES,weights,strict=True):
            for y,v in margins(m,i,e).items():
                assert p*v+(1-p)*margins(m,j,e)[y]<0
    for m in modes:
        for k in singles:
            assert max(margins(m,k,e).values())<=s.LOW
    assert covered<=set(s.CASES) and upper==11-len(singles)-len(pairs)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from pathlib import Path
    report = Path(__file__).with_name('SharedWindow.md').read_text()
    def checked(rows,modes,e,ids,x,upper,edges):
        audit(rows,modes,e,ids,x,upper,edges,report)
        count = {0:0,.0001:7,.001:11,.01:11}[e]
        sign = ''.join('+' if v>0 else '−' if v<0 else '0' for v in x)
        keys = ', '.join(map(str,ids)) or 'None'
        line = f'| {100*e:g}% | {count} | {upper} | {upper} | {upper} | {sign} | {keys} |'
        assert report.splitlines().count(line)==1
    s.run(checked)
    guide = (Path(__file__).resolve().parents[1]/'article/Evidence.md').read_text()
    assert 'For each of the other 11, [some pattern of gains within 0.1% of unity]' in guide
    assert 'reduced the maximum to six. The same four gains reversed those six for both materials.' in guide
