"""Shared observation law and analytic action target."""
from pathlib import Path
from itertools import product
import numpy as np
from action_positive import EDGES,ACTIONS,CHANNELS,material,prepare,overlap


def check(x,y):
    np.testing.assert_allclose(x,y,rtol=1e-10,atol=1e-20)


def norm2(x):
    d = x*x
    return np.stack([d[:,:,0],d[:,:,1],d[:,:,2:].sum(axis=2)],axis=2)


def score(seed):
    coords = np.array([(a,b,i,j) for a,b in EDGES for i in range(17)
                       for j in range(17) if abs(i-j)==1]).T
    x,y,u,v,_ = prepare(material('reference',seed),*coords)
    _,_,a,b,_ = prepare(material('neural',seed),*coords)
    shared = overlap(x,y,2,3)[:,None,None]/125
    base = shared*norm2(u-v)/4
    zero = (norm2(u)+norm2(v))/2
    known = (norm2(a-u)+norm2(b-v))/2
    saving = shared*norm2((a-u)-(b-v))/4
    excess = (1-shared)*known+shared*norm2(((a-u)+(b-v))/2)
    pred = (a+b)/2
    risk = (1-shared)*known+shared*(norm2(pred-u)+norm2(pred-v))/2
    check(risk,base+excess)
    check(excess,known-saving)
    assert not known[:,:,0].any()
    return np.array([z.mean(axis=0) for z in (base,risk,zero,known,excess,saving)])


def sign(x,y):
    return 0 if abs(x-y)<=max(1e-20,1e-10*max(x,y)) else 1 if x>y else -1


def main():
    rows = (Path(__file__).parent/'action-population.txt').read_text().splitlines()
    for seed in (142,251):
        table = score(seed)
        prior = {r[2]:tuple(map(float,r[7:9])) for r in map(str.split,rows)
                 if r[:2]==['means',str(seed)]}
        for i,j in product(range(4),range(3)):
            key = ACTIONS[i]+'_'+CHANNELS[j]
            own,ref = prior[key]
            base,risk,zero,known,excess,saving = table[:,i,j]
            check(base,ref)
            assert sign(risk,base)>=0
            print(seed,key,sign(own,ref),sign(risk,base),sign(risk,zero),
                  *(f'{v:.12e}' for v in (own,base,risk,zero,known,excess,saving)),
                  f'{saving/known:.12e}' if known else 'undefined')


if __name__=='__main__':
    main()
