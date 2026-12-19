"""Independent angular model, weighted linear regression and Gram eigenvalues."""
from collections import Counter
from itertools import product
from math import radians, sin, cos, sqrt, log, fsum
from pathlib import Path
import numpy as np

NAMES = ('Full','Planar','Ring','Masked','Noisy')


def dot(u,v):
    return fsum(a*b for a,b in zip(u,v,strict=True))


def spectrum(columns):
    gram = np.array([[dot(a,b) for b in columns] for a in columns])
    # This independent check knows the exact zero direction in each
    # deficient layout. Drop that coordinate before taking square roots.
    eigen = np.linalg.eigvalsh(gram)
    assert min(eigen)>0
    return list(np.sqrt(eigen[::-1]))+[0.]*(3-len(columns))


def separate(rows):
    u,v,*targets = map(list,zip(*rows,strict=True))
    # Regress on a constant and the lobe after taking out the cosine
    # through the weights. The ring has exactly one unique lobe value.
    weights = [x*x for x in u]
    ratio = [y/x for x,y in zip(u,v,strict=True)]
    def mean(x):
        return dot(weights,x)/fsum(weights)
    dx = [x-mean(ratio) for x in ratio]
    residuals = []
    for col in targets:
        y = [b/a for a,b in zip(u,col,strict=True)]
        dy = [t-mean(y) for t in y]
        if max(ratio)-min(ratio)<1e-14:
            slope = 0.
        else:
            slope = dot(weights,[a*b for a,b in zip(dx,dy,strict=True)])/dot(weights,[a*a for a in dx])
        residuals.append([a*(t-slope*s) for a,t,s in zip(u,dy,dx,strict=True)])
    return targets,residuals


def alternate(name,p,sigma):
    angles = [(i,0) for i in (-65,-43,-27,-8,15,25,37,50)]
    if name=='Ring':
        angles = [(37,i) for i in range(0,360,30)]
    elif name in ('Full','Noisy'):
        angles += [(18,90),(38,-90),(65,47),(43,160)]
    rows = []
    for j,(theta,phi) in enumerate(angles):
        t,az = radians(theta),radians(phi)
        q,k = cos(t/2),cos(t)
        reflect = q**p
        h = sin(t)*(.3+.5*reflect) + k*.5*p*reflect*sin(t/2)/q
        scale = sqrt(2)*sigma*(10 if name=='Noisy' and j>=8 else 1)
        rows.append([x/scale for x in (k,k*reflect,.05*k*reflect*p*log(q),
                                         .01*h*cos(az),.01*h*sin(az))])
    fixed,residual = separate(rows)
    if name in ('Masked','Planar'):
        assert all(v==0. for v in fixed[-1])
        fixed.pop()
        residual.pop()
    if name=='Ring':
        assert max(map(abs,residual[0]))<1e-10
        residual.pop(0)
    return [spectrum(fixed)[-1],*spectrum(residual)]


def main():
    rows = Path(__file__).with_name('results.txt').read_text().splitlines()[1:-1]
    pending = set(product(NAMES,(4,16,64),(.001,.01)))
    counts = Counter()
    for line in rows:
        fields = line.split()
        key = fields[0],int(fields[1]),float(fields[2])
        pending.remove(key)
        expected = alternate(*key)
        np.testing.assert_allclose([float(v) for v in fields[7:11]],expected,rtol=1e-8,atol=1e-8)
        state = 'unresolved' if expected[-1]==0 else 'weak' if expected[-1]<1 else 'strong'
        assert fields[11]==state and fields[12]==str((expected[0]>=1)!=(expected[-1]>=1))
        counts[state] += 1
        counts['changed'] += fields[12]=='True'
        if state=='unresolved':
            assert fields[13:]==['-']*6
        else:
            assert fields[13:15]!=['-','-'] and fields[15:]==['False']*4
            near = float(fields[14])
            assert abs(near/expected[-1]-1)<1e-5
            for value in fields[13:15]:
                assert (float(value)>=1)==(expected[-1]>=1)
    assert not pending
    assert counts == dict(strong=5,weak=7,unresolved=18,changed=7)
    print('PASS angular derivatives, weighted residuals, spectra and all 30 decisions')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
