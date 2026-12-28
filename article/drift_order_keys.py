"""Input-only ties and cancellation of repeated material displacements."""
from collections import Counter
from hashlib import sha256
import numpy as np
from drift_order_pairs import HERE,TOL,calculations,get_fields,channel,store,drift,rms,classify

PLAN = '3baaf752f9bc7ac510774e75f14a0ad4ab7dbbd9fd99e97ec2a3f7080adfe24f'


def weights(keys):
    out = Counter()
    for key,sign in zip(keys,(-1,1,1,-1),strict=True):
        out[key] += sign
    return {k:v for k,v in out.items() if v}


def relation(a,b):
    if a==b:
        return 'equal' if a else 'zero'
    if a=={k:-v for k,v in b.items()}:
        return 'opposite'
    return 'other'


def lookup(keys,fields):
    out = {}
    for arm,values in zip(keys,fields,strict=True):
        for row,cells in zip(arm,values,strict=True):
            for key,v in zip(row,cells,strict=True):
                if key in out:
                    assert np.array_equal(v,out[key])
                out[key] = v
    return out


def tests(fields,support,keys):
    rows = [[weights(k) for k in arm] for arm in keys]
    kinds = [relation(a,b) for a,b in zip(*rows,strict=True)]
    identical = np.array([k!='other' for k in kinds])
    assert identical[support==0].all()
    for bits,c,measured,_,bounds,plain,_,_ in calculations(fields,support):
        x = [channel(a,c) for a in fields]
        y = [store(a,bits,c) for a in x]
        before,after = lookup(keys,x),lookup(keys,y)
        delta = {k:float(rms(after[k]-v)) for k,v in before.items()}
        tighter = np.array([[sum(abs(w)*delta[key] for key,w in row.items()) for row in arm] for arm in rows])
        prior = np.array([drift(a) for a in x])
        assert np.all(tighter<=bounds+1e-15)
        assert np.all(abs(measured-prior)<=tighter+1e-15)
        gap = prior[1]-prior[0]
        old,new = classify(gap),classify(measured[1]-measured[0])
        assert np.all(old[identical]==0) and np.all(new[identical]==0)
        net = abs(abs(gap)-TOL)>tighter.sum(axis=0)+1e-15
        low = np.maximum(0.,prior-tighter)
        high = prior+tighter
        l,h = low[1]-high[0],high[1]-low[0]
        box = (l>TOL+1e-15)|(h< -TOL-1e-15)|((l> -TOL+1e-15)&(h<TOL-1e-15))
        masks = np.stack([plain,plain|identical,net|identical,box|identical])
        assert np.all(masks[1:]>=masks[:-1]) and np.all(new[masks[-1]]==old[masks[-1]])
        yield bits,c,kinds,old,masks,tighter,prior


if __name__=='__main__':
    assert __debug__ and sha256((HERE/'DriftOrderKeysPlan.md').read_bytes()).hexdigest()==PLAN
    print('bits output n zero equal opposite other unexplained_ties plain plus_identity grouped interval')
    for bits,c,kinds,labels,masks,_,_ in tests(*get_fields(True)):
        unexplained = sum(k=='other' and v==0 for k,v in zip(kinds,labels,strict=True))
        summaries = []
        for mask in masks:
            n = int(mask.sum())
            ties = int(np.sum(mask&(labels==0)))
            summaries.append(f'{n}/{ties}/{n-ties}/{n-int(masks[0].sum())}')
        print(bits,c,len(kinds),*(kinds.count(k) for k in ('zero','equal','opposite','other')),
              unexplained,*summaries)
