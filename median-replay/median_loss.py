"""Check conditional losses by direct geometry as well as integrated substitutions."""
from pathlib import Path
from math import fsum,sqrt
import sys
import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[1]/'return-risk'))
from integrate import fixed
from decide_risk import pooled,interval,strict

CONTROLS = ('Midpoint',4,'One heat')
CHANNELS = ('Normal chord','Roughness')


def independent(fields,events,normal,times=721,block=1024):
    # Scores from pair geometry. No bit codes, saved representatives or
    # reconstructed per-channel substitutions enter these calculations.
    if not events or times<=0 or block<=0:
        raise ValueError('Empty data or invalid dimensions')
    peak = 0.
    sums = [[],[],[]]
    for j in range(0,len(events),block):
        _,indices,widths,probs,left,right,_ = zip(*events[j:j+block],strict=True)
        assert min(indices)>=0 and max(indices)<times
        assert 0<min(widths)<=max(widths)<=1 and 0<min(probs)<=max(probs)<1
        u,v = (np.stack([fields[key] for key in keys]) for keys in (left,right))
        if normal:
            assert u.ndim==3 and u.shape[-1]==3
            for a in (u,v):
                norm = np.sqrt(np.sum(a*a,axis=-1,keepdims=True))
                np.testing.assert_allclose(norm,1.,atol=1e-12,rtol=0.)
            u = u/np.sqrt(np.sum(u*u,axis=-1,keepdims=True))
            v = v/np.sqrt(np.sum(v*v,axis=-1,keepdims=True))
            gap2 = np.sum((u-v)**2,axis=-1)
        else:
            assert u.ndim==2
            gap2 = (u-v)**2
        assert gap2.shape[1]==16 and np.isfinite(gap2).all()
        peak = max(peak,float(np.sqrt(gap2.max())))
        p = np.asarray(probs)[:,None]
        median = np.minimum(p,1-p)*gap2
        ambient = p*(1-p)*gap2
        if normal:
            chord_sum2 = np.sum((u+v)**2,axis=-1)
            magnitude = np.hypot(2*p-1,np.sqrt(p*(1-p)*chord_sum2))
            free = 2*ambient/(1+magnitude)
            assert np.all(np.abs(free-ambient-free*free/4)<1e-14)
        else:
            free = ambient
        assert np.all(ambient<=free+1e-14) and np.all(free<=median+1e-14)
        assert np.all(median<=2*ambient+1e-14)
        for dest,values in zip(sums,(median,ambient,free),strict=True):
            dest.append(fsum(float(w)*float(e) for w,e in zip(widths,values.mean(axis=1),strict=True)))
    return peak,*(fsum(s)/times for s in sums)


def verify(fields,events,weights,normal,free,times=721):
    median,ambient = weights
    peak,mse = fixed(fields,median,normal,times)
    _,a = fixed(fields,ambient,normal,times)
    values = independent(fields,events,normal,times)
    for x,y in zip((peak,sqrt(mse),sqrt(a),sqrt(free)),
                   (values[0],*map(sqrt,values[1:])),strict=True):
        if abs(x-y)>1e-12:
            raise ArithmeticError('Disagreement in peak or integrated loss')
    assert sqrt(mse)<=sqrt(2*free)+1e-12
    return peak,mse


def decide(branches,baseline,eps,normal):
    assert set(branches)=={2,3,4} and 0<=eps<1e-15
    pooled_score = pooled([branches[k] for k in (2,3,4)])
    candidate = interval(pooled_score[1],eps,normal)
    choices = {key:strict(interval(baseline[key][1],eps,normal),candidate)
               for key in CONTROLS}
    assert sqrt(pooled_score[1])<=sqrt(2*baseline['Free'][1])+1e-12
    return pooled_score,choices
