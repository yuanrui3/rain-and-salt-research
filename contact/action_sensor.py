"""Swap observation and response models separately on the same true worlds."""
from itertools import product
from pathlib import Path
import numpy as np
from action_target import EDGES,ACTIONS,CHANNELS,material,prepare,norm2,check,sign

N = len(EDGES)*32
TOTAL = N*250
CATEGORIES = ('correct','wrong','both','neither')


def meet(*centers):
    return np.maximum(5-(np.maximum.reduce(centers)-np.minimum.reduce(centers)),0).prod(axis=0)


def bank(seed):
    coords = np.array([(a,b,i,j) for a,b in EDGES for i in range(17)
                       for j in range(17) if abs(i-j)==1]).T
    return [prepare(material(mode,seed),*coords)[:4] for mode in ('reference','neural')]


def score(seed):
    models = bank(seed)
    totals = np.zeros((2,2,4,3))
    detail = np.zeros((4,4,3))
    counts = np.zeros((2,4),dtype=np.int64)
    for side in (0,1):
        center = models[0][side]
        truth = models[0][side+2]
        for sensor,model in enumerate(models):
            x,y = model[side],model[1-side]
            a,b,c = meet(center,x),meet(center,y),meet(center,x,y)
            groups = np.stack([a-c,b-c,c,125-a-b+c])
            assert groups.min()>=0 and np.all(groups.sum(axis=0)==125)
            counts[sensor] += groups.sum(axis=1)
            for response,effects in enumerate(models):
                u,v = effects[side+2],effects[3-side]
                mid = (u+v)/2
                for g,pred in enumerate((u,v,mid,mid)):
                    loss = (groups[g,:,None,None]*norm2(pred-truth)).sum(axis=0)
                    totals[sensor,response] += loss
                    if sensor==response==1:
                        detail[g] += loss
    assert np.all(counts.sum(axis=1)==TOTAL)
    assert counts[0,1]==counts[0,3]==0
    check(totals[1,1],detail.sum(axis=0))
    check(totals[:,0,:,0],totals[:,1,:,0])
    return counts,totals/TOTAL,detail/TOTAL


def main():
    prior = [r.split() for r in (Path(__file__).parent/'action-target.txt').read_text().splitlines()]
    for seed in (142,251):
        counts,table,parts = score(seed)
        for label,row in zip(('A','N'),counts,strict=True):
            print('support',seed,label,*row,'error',f'{(2*row[1]+row[2]+row[3])/(2*TOTAL):.12e}')
        for g,label in enumerate(CATEGORIES):
            k = counts[1,g]
            print('group',seed,label,f'{k/TOTAL:.12e}',[0,1,.5,.5][g] if k else 'undefined')
        for i,j in product(range(4),range(3)):
            key = ACTIONS[i]+'_'+CHANNELS[j]
            aa,an,na,nn = table[:,:,i,j].ravel()
            row, = [r for r in prior if r[:2]==[str(seed),key]]
            check([aa,an],list(map(float,row[6:8])))
            assert all(sign(v,aa)>=0 for v in (an,na,nn))
            print('loss',seed,key,sign(na,an),sign(nn,an),sign(nn,na),
                  *(f'{x:.12e}' for x in [aa,an,na,nn,na-aa,an-aa,nn-na-an+aa,*parts[:,i,j]]))


if __name__=='__main__':
    main()
