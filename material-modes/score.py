"""Compare two already specified materials on identical quadruples."""
from math import sqrt,isfinite
import numpy as np
from modes import classify,measure
from diagonal import audit

METRICS = ('level','history','schedule','interaction','endpoint','contrast','drift')
COUNTS = {'all':6906894,'one':94178}


def archive(text,method,channel,group):
    prefix = [method,'error',channel]
    r, = [s.split() for s in text.splitlines() if s.split()[:3]==prefix]
    if len(r)!=7 or group not in COUNTS:
        raise ValueError('archive schema')
    value = float(r[3 if group=='all' else 5])
    if not isfinite(value) or value<0:
        raise ValueError('archive value')
    return value


def check_patch(q):
    if q.shape!=(218,16,4) or not np.isfinite(q).all():
        raise ValueError('patch shape or values')
    if (np.abs(np.linalg.norm(q[:,:,:3],axis=2)-1)>1e-10).any():
        raise ValueError('normal length')
    if (q[:,:,2]<=0).any() or (q[:,:,3]<.04).any() or (q[:,:,3]>1).any():
        raise ValueError('normal orientation or roughness range')


def independent_decision(x,y):
    def sign(v):
        return int(v>1e-14)-int(v< -1e-14)
    return {(-1,-1):'table both',(1,1):'network both',
            (-1,1):'table endpoints, network drift',
            (1,-1):'network endpoints, table drift'}.get((sign(x),sign(y)),'tie')


def evaluate(q,group,previous):
    n,terms = measure(q,group=='one')
    m,other = audit(q,group=='one')
    if n!=m or n!=COUNTS[group]:
        raise ValueError('case count')
    values = (*terms,sum(terms),4*(terms[1]+terms[3]),16*terms[3])
    for v,w in zip(values,other,strict=True):
        if not (isfinite(v) and isfinite(w) and min(v,w)>=0 and abs(v-w)<=1e-15):
            raise ValueError('inconsistent energy')
    if max(abs(sqrt(r[-1])-previous) for r in (values,other))>1e-10:
        raise ValueError('archived drift mismatch')
    return values,other


def differences(a,b):
    return [x-y for x,y in zip(a,b,strict=True)]


def compare(target,network,lookup,archives):
    for patch in (target,network,lookup):
        check_patch(patch)
    lines = ['group channel method '+' '.join(METRICS)]
    for group,count in COUNTS.items():
        lines.append(f'cases {group} {count}')
        for channel,cols in [('normal',slice(0,3)),('roughness',slice(3,4))]:
            scores = {}
            for method,patch in [('neural',network),('lookup',lookup)]:
                previous = archive(archives[method],method,channel,group)
                scores[method] = evaluate(patch[:,:,cols]-target[:,:,cols],group,previous)
            delta,other = [differences(x,y) for x,y in zip(scores['lookup'],scores['neural'],strict=True)]
            decision = classify(delta[4],delta[6])
            if decision!=independent_decision(other[4],other[6]):
                raise ValueError('decision mismatch')
            for label,row in [('neural',scores['neural'][0]),('lookup',scores['lookup'][0]),('difference',delta)]:
                lines.append(' '.join([group,channel,label,*[f'{v:.16e}' for v in row]]))
            lines.append(f'decision {group} {channel} {decision}')
    return '\n'.join(lines)+'\n'
