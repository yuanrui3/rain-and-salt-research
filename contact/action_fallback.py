"""Change the decision only when neither neural candidate is supported."""
from itertools import product
from pathlib import Path
import numpy as np
from action_sensor import bank,N,TOTAL,check,sign,norm2,ACTIONS,CHANNELS

RULES = ('prior','center','box','privileged')


def counts(models,side):
    truth = models[0][side].T
    other = models[0][1-side].T
    left = models[1][side].T
    right = models[1][1-side].T
    result = np.zeros((4,N,3),dtype=np.int64)
    for offset in product(range(-2,3),repeat=3):
        z = truth+offset
        a,b = abs(z-left),abs(z-right)
        bad = (a.max(axis=1)>2)&(b.max(axis=1)>2)
        result[0,bad,2] += 1
        for r,k in enumerate((0,2),1):
            gap = (np.maximum(a[bad]-k,0)**2-np.maximum(b[bad]-k,0)**2).sum(axis=1)
            result[r,np.flatnonzero(bad),np.where(gap<0,0,np.where(gap>0,1,2))] += 1
        common = abs(z[bad]-other[bad]).max(axis=1)<=2
        result[3,np.flatnonzero(bad),2*common.astype(int)] += 1
    assert np.all(result.sum(axis=2)==result[0,:,2])
    return result


def score(seed):
    models = bank(seed)
    summary = np.zeros((4,3),dtype=np.int64)
    errors = np.zeros((4,4,3))
    for side in range(2):
        freq = counts(models,side)
        summary += freq.sum(axis=1)
        a,b = models[1][side+2],models[1][3-side]
        for k,pred in enumerate((a,b,(a+b)/2)):
            losses = norm2(pred-models[0][side+2])
            errors += np.einsum('ri,ijk->rjk',freq[:,:,k],losses)/TOTAL
    return summary,errors


def main():
    archive = [r.split() for r in (Path(__file__).parent/'action-sensor-checked.txt').read_text().splitlines()]
    for seed in (142,251):
        summary,errors = score(seed)
        row, = [r for r in archive if r[:3]==['support',str(seed),'N']]
        _,wrong,both,neither = map(int,row[3:7])
        for name,(a,b,c) in zip(RULES,summary,strict=True):
            assert a+b+c==neither
            print('rule',seed,name,a,b,c,f'{(b+c/2)/neither:.12e}',f'{(b+c/2+wrong+both/2)/TOTAL:.12e}')
        for i,j in product(range(4),range(3)):
            key = ACTIONS[i]+'_'+CHANNELS[j]
            row, = [r for r in archive if r[:3]==['loss',str(seed),key]]
            an,na,nn = map(float,row[7:10])
            tail = errors[:,i,j]
            check(tail[0],float(row[-1]))
            scores = tail+sum(map(float,row[-4:-1]))
            check(scores[0],nn)
            print('loss',seed,key,*(f'{x:.12e}' for x in [*scores,*tail]),
                  sign(scores[1],scores[2]),*(sign(x,y) for x in scores[1:] for y in (nn,an,na)))


if __name__=='__main__':
    main()
