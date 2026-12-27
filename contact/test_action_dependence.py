"""Optimize the third coordinate by subset assignment and replay both extremes."""
from itertools import permutations
from pathlib import Path
import numpy as np
from action_sensor import bank,N


def assignment(scores,p,sign):
    dp = {0:(0,())}
    for i,j in enumerate(p):
        new = {}
        for mask,(cost,path) in dp.items():
            for k in range(5):
                bit = 1<<k
                if bit&mask:
                    continue
                candidate = (cost+sign*scores[i,j,k],path+(k,))
                if mask|bit not in new or candidate<new[mask|bit]:
                    new[mask|bit] = candidate
        dp = new
    return dp[31]


def replay(models,xyz):
    counts = np.zeros(2,dtype=int)
    for side in (0,1):
        z = models[0][side].T+xyz
        scores = []
        for c in models[1][:2]:
            center = c.T
            box = np.clip(z,center-2,center+2)
            scores.append([np.sum((z-p)**2,axis=1) for p in (center,box)])
        for r in range(2):
            a,b = scores[side],scores[1-side]
            valid = (a[1]==0)|(b[1]==0)
            # Use the box rule when a candidate is supported, preserving shared ties.
            margin = np.where(valid,a[1]-b[1],a[r]-b[r])
            counts[r] += int(np.sum(1+np.sign(margin)))
    return counts


def main():
    rows = [r.split() for r in (Path(__file__).parent/'action-dependence.txt').read_text().splitlines()]
    fields = {tuple(int(i)+2 for i in r[1:4]):tuple(map(int,r[4:6])) for r in rows if r[0]=='offset'}
    assert len(fields)==125
    scores = {k:u-v for k,(u,v) in fields.items()}
    lo,hi,den = next(map(int,r[1:]) for r in rows if r[0]=='integer')
    assert den==40*N
    banks = [bank(s) for s in (142,251)]
    for sign,target,label in [(1,lo,'min'),(-1,hi,'max')]:
        cost,p,q = min((v,p,q) for p in permutations(range(5)) for v,q in [assignment(scores,p,sign)])
        assert cost==sign*target
        assert ['witness','id',label,*map(str,p+q)] in rows
        direct = 0
        for i,j,k in zip(range(5),p,q,strict=True):
            observed = sum(replay(m,(i-2,j-2,k-2)) for m in banks)
            assert tuple(observed)==fields[i,j,k]
            direct += observed[0]-observed[1]
        assert direct==target


if __name__=='__main__':
    main()
