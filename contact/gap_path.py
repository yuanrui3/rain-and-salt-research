"""Exact equal-transcript criterion and exhaustive finite oracle."""
from itertools import product
from pathlib import Path
import numpy as np


def predict(x,y,r,d):
    gap = y-x
    step = abs(np.diff(gap,axis=-1))
    ok = (abs(gap)<=2*r).all(axis=-1)&(step<=2*d).all(axis=-1)
    changes = np.count_nonzero(step,axis=-1)
    travel = step.sum(axis=-1)
    middle = (x+y)//2
    a,b = middle-x,middle-y
    assert ((middle>=np.minimum(x,y))&(middle<=np.maximum(x,y))).all()
    da,db = (abs(np.diff(v,axis=-1)) for v in (a,b))
    valid = (np.maximum(abs(a),abs(b))<=r).all(axis=-1)&(np.maximum(da,db)<=d).all(axis=-1)
    assert np.array_equal(valid,ok)
    assert np.array_equal(changes,np.count_nonzero(da+db,axis=-1))
    assert np.array_equal(travel,(da+db).sum(axis=-1))
    return np.where(ok,changes,-1),np.where(ok,travel,-1)


def exhaustive(n,results):
    words = np.array(list(product(range(4),repeat=n)),dtype=np.int16)
    # Every observed word is tried against every ordered pair of input words.
    errors = words[None,:,:]-words[:,None,:]
    delta = np.abs(np.diff(errors,axis=-1))
    amplitude = np.abs(errors).max(axis=-1)
    speed = delta.max(axis=-1,initial=0)
    for start in range(0,len(words),8):
        idx = slice(start,start+8)
        amp = np.maximum(amplitude[idx,None,:],amplitude[None,:,:])
        rate = np.maximum(speed[idx,None,:],speed[None,:,:])
        steps = delta[idx,None,:,:]+delta[None,:,:,:]
        costs = ((steps>0).sum(axis=-1),steps.sum(axis=-1))
        for (r,d),row in results.items():
            feasible = (amp<=r)&(rate<=d)
            exact = [np.where(feasible,c,999).min(axis=-1) for c in costs]
            a,b = predict(words[idx,None,:],words[None,:,:],r,d)
            for expected,actual in zip(exact,(a,b),strict=True):
                expected[expected==999] = -1
                row[2] += int(np.count_nonzero(expected!=actual))
            row[0] += a.size
            row[1] += int((a>=0).sum())


def archive():
    root = Path(__file__).parent
    gaps,prior = [],[]
    for line in (root/'anchor-bias.txt').read_text().splitlines():
        row = line.split()
        if row[0]=='gap':
            gaps.append(list(map(int,row[1:])))
            prior.append([])
        elif row[0]=='limit':
            prior[-1].append((-1,-1) if row[2]=='infeasible' else tuple(map(int,row[2:])))
    assert len(gaps)==3
    orders = (root/'anchor-order.txt').read_text().splitlines()[1:19]
    for line in orders:
        name,*counts = line.split()
        seq = list(range(17))
        if name=='reverse':
            seq.reverse()
        else:
            seq.append(seq.pop(int(name)))
        seq.append(17)
        for k,g in enumerate(gaps):
            y = np.array(g)[seq]+100
            x = np.full_like(y,100)
            options = [range(max(u,v)-1,min(u,v)+2) for u,v in zip(x.tolist(),y.tolist(),strict=True)]
            observations = np.array(list(product(*options)))
            first,second = [abs(np.diff(observations-v,axis=1)) for v in (x,y)]
            for d in range(3):
                allowed = np.maximum(first,second).max(axis=1)<=d
                s = first[allowed]+second[allowed]
                actual = (np.count_nonzero(s,axis=1).min(),s.sum(axis=1).min()) if len(s) else (-1,-1)
                assert actual==predict(x,y,1,d)
                if d==1:
                    assert allowed.sum()==int(counts[k])
                if name=='16':
                    assert actual==prior[k][d]
    print('PASS three gap series, 18 orders and three step limits')


def main():
    results = {p:[0,0,0] for p in product(range(3),repeat=2)}
    for n in range(1,5):
        exhaustive(n,results)
    print('R D input_pairs feasible cost_mismatches')
    for (r,d),row in results.items():
        print(r,d,*row)
        assert row[2]==0
    archive()


if __name__=='__main__':
    main()
