"""Change dependence without changing any one-reading marginal."""
from itertools import permutations,product
from pathlib import Path
import numpy as np
from action_sensor import N,bank,norm2,ACTIONS,CHANNELS,check

LEVELS = range(-2,3)
OFFSETS = list(product(LEVELS,repeat=3))


def by_error(seed):
    models = bank(seed)
    counts = np.zeros((125,2),dtype=np.int64)
    losses = np.zeros((125,2,4,3))
    for side in (0,1):
        origin = models[0][side].T
        a,b = models[1][side].T,models[1][1-side].T
        truth = models[0][side+2]
        u,v = models[1][side+2],models[1][3-side]
        table = [norm2(z-truth) for z in (u,v,(u+v)/2)]
        for t,noise in enumerate(OFFSETS):
            x,y = abs(origin+noise-a),abs(origin+noise-b)
            left,right = x.max(axis=1)<=2,y.max(axis=1)<=2
            bad = ~(left|right)
            for rule,r in enumerate((0,2)):
                delta = right.astype(int)-left.astype(int)
                delta[bad] = (np.maximum(x[bad]-r,0)**2-np.maximum(y[bad]-r,0)**2).sum(axis=1)
                counts[t,rule] += 2*(delta>0).sum()+(delta==0).sum()
                for mask,err in zip((delta<0,delta>0,delta==0),table,strict=True):
                    losses[t,rule] += err[mask].sum(axis=0)
    return counts,losses


def validate(seed,counts,losses):
    archive = [r.split() for r in (Path(__file__).parent/'action-fallback.txt').read_text().splitlines()]
    sub = [r for r in archive if r[1]==str(seed)]
    check(counts.mean(axis=0)/(4*N),[float(r[-1]) for r in sub if r[2] in ('center','box')])
    for k,c in product(range(4),range(3)):
        row, = [r for r in sub if r[2]==ACTIONS[k]+'_'+CHANNELS[c]]
        check(losses[:,:,k,c].mean(axis=0)/(2*N),list(map(float,row[4:6])))


def schedules():
    perm = list(permutations(range(5)))
    pairs = list(product(perm,repeat=2))
    index = np.array([[25*i+5*p[i]+q[i] for i in range(5)] for p,q in pairs])
    assert index.shape==(14400,5)
    return pairs,index


def totals():
    runs = []
    for seed in (142,251):
        run = by_error(seed)
        validate(seed,*run)
        runs.append(run)
    counts,losses = [sum(parts) for parts in zip(*runs,strict=True)]
    return counts,losses.reshape(125,2,12)


def summarize(counts,losses):
    pairs,index = schedules()
    names = ['id']+[a+'_'+c for a,c in product(ACTIONS,CHANNELS)]
    for key in names:
        if key=='id':
            table = counts
            scale = 8*N
        else:
            table = losses[:,:,names.index(key)-1]
            scale = 4*N
        scores = table[index].sum(axis=1)
        diff = scores[:,0]-scores[:,1]
        margin = 0 if key=='id' else np.maximum(1e-20*scale*5,1e-10*scores.max(axis=1))
        signs = (diff>margin).astype(int)-(diff < -margin).astype(int)
        delta = table[:,0]-table[:,1]
        check(diff.mean()/5/scale,delta.mean()/scale)
        lo,hi = int(diff.argmin()),int(diff.argmax())
        assert pairs[0]==(tuple(range(5)),)*2
        values = [delta.mean()/scale,*(diff[j]/(5*scale) for j in (0,lo,hi))]
        print('score',key,*(f'{x:.12e}' for x in values),*(int((signs==k).sum()) for k in (-1,0,1)))
        for tag,j in [('min',lo),('max',hi)]:
            offsets = [OFFSETS[k] for k in index[j]]
            assert all(sorted(col)==list(LEVELS) for col in zip(*offsets,strict=True))
            print('witness',key,tag,*pairs[j][0],*pairs[j][1])
        if key=='id':
            print('integer',int(diff[lo]),int(diff[hi]),5*scale)
            for xyz,row in zip(OFFSETS,counts,strict=True):
                print('offset',*xyz,*row)


if __name__=='__main__':
    summarize(*totals())
