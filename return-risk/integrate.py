"""Peak over the full domain and RMS over uniform heat, clock and sites."""
from math import fsum,sqrt
import numpy as np
from batch_loss import batch
from direct_risk import compare,normalize
from weights_table import BITS
from decide_risk import interval,pooled,smallest,verdict

MODES = ('Midpoint',*BITS,'Oracle','Free','One heat')


def pairs(fields,items,normal):
    x,y = (np.stack([fields[key] for key in keys]) for keys in zip(*items,strict=True))
    if normal:
        x,y = normalize(x),normalize(y)
        gap = np.minimum(np.linalg.norm(x-y,axis=-1),2.)
    else:
        gap = np.abs(x-y)
    if gap.ndim!=2 or not np.isfinite(gap).all():
        raise ValueError('Expected finite site distances')
    return x,y,gap


def radius(fields,events,normal):
    unique = sorted({(a,b) for i,k,w,p,a,b,codes in events})
    d = pairs(fields,unique,normal)[2].max()
    return float(2*np.sin(.5*np.arcsin(d/2))) if normal else float(d/2)


def fixed(fields,substitutions,normal,times):
    if not substitutions:
        return 0.,0.
    _,_,d = pairs(fields,list(substitutions),normal)
    assert all(w>=0 for w in substitutions.values())
    mean = fsum(float(w)*float(v) for w,v in zip(substitutions.values(),np.mean(d*d,axis=1),strict=True))
    return float(d.max()),mean/times


def compute(fields,events,substitutions,normal,cap,times=721,block=1024):
    assert events and block>0 and times>0
    maxima = dict.fromkeys(MODES[:-1],0.)
    means = {key:[] for key in maxima}
    for j in range(0,len(events),block):
        piece = events[j:j+block]
        _,ticks,sizes,p,left,right,codes = zip(*piece,strict=True)
        assert min(ticks)>=0 and max(ticks)<times
        assert 0<min(sizes)<=max(sizes)<=1 and 0<min(p)<=max(p)<1
        a,b,gaps = pairs(fields,list(zip(left,right,strict=True)),normal)
        q = dict(zip(BITS,np.asarray(codes).T,strict=True))
        result = batch(gaps,p,q,cap,normal)
        compare(a,b,p,q,cap,normal,result)
        for name,(loss,x,y) in result.items():
            maxima[name] = max(maxima[name],float(x.max()),float(y.max()))
            means[name].append(float(np.dot(sizes,loss.mean(axis=1))))
    out = {k:(maxima[k],fsum(means[k])/times) for k in maxima}
    out['One heat'] = fixed(fields,substitutions,normal,times)
    return out


def combine(summaries,cap,uncertainty,normal,costs):
    assert len(summaries)==3 and all(set(row)==set(MODES) for row in summaries)
    total = {k:pooled([row[k] for row in summaries]) for k in MODES}
    for k in MODES[:-2]:
        assert abs(total[k][0]-cap)<=1e-12
    assert total['Free'][1]<=total['Oracle'][1]+1e-14
    assert all(total['Oracle'][1]<=total[k][1]+1e-14 for k in MODES[:-2])
    ranges = {k:interval(v[1],uncertainty,normal) for k,v in total.items()}
    decisions = {b:verdict(ranges[b],total[b][0],cap,costs[b],
                           ranges['Midpoint'],ranges['One heat']) for b in BITS}
    first = tuple(smallest({b:decisions[b][i] for b in BITS}) for i in (0,1))
    return total,decisions,first


def crosscheck(first,second):
    assert first.keys()==second.keys()
    for key,(peak,mse) in first.items():
        p,q = second[key]
        if abs(peak-p)>1e-12 or abs(sqrt(mse)-sqrt(q))>1e-12:
            raise ArithmeticError('Evaluator mismatch')
