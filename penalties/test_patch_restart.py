"""Prefix optimum from left reach, independently of forward greedy selection."""
import numpy as np
from pathlib import Path
from patch_restart import fixture,load_model,family,trajectory,solve,TOL,cover


def check(y,t):
    first = []
    dp = [0]
    left = 0
    for i in range(len(y)):
        while (y[i]-y[left]).max()>t:
            left += 1
        first.append(left)
        dp.append(dp[first[left]]+1)
    cells = cover(y,t)
    assert dp[-1]==len(cells)
    next_index = 0
    for i,j,k in cells:
        assert i==next_index and i<=j<=k<len(y)
        assert np.max(np.abs(y[i:k+1].astype(np.int16)-y[j]))<=t
        next_index = k+1
    assert next_index==len(y)
    return dp[-1]


def audit():
    assert check(np.array([[0],[2]],dtype=np.uint8),1)==2
    assert check(np.array([[0],[1],[2]],dtype=np.uint8),1)==1
    model = load_model()
    states,_,events = fixture(model)
    report = {t:[] for t in TOL}
    for z,e in zip(states,events['cold']):
        grid = family(z)
        rows,y = trajectory(z,e,grid,model)
        assert (np.diff(rows)>0).all() and rows[0]==0 and rows[-1]<len(grid)
        sizes = {t:check(y,t) for t in (*TOL,32)}
        for t,(n,_) in zip(TOL,solve(grid,rows,y),strict=True):
            assert sizes[2*t]<=n<=sizes[t]
            report[t].append((sizes[t],n))
    archive = []
    for t,values in report.items():
        a,b = np.array(values).T
        widths = np.ceil(np.log2(a)).astype(int)
        change = widths-np.ceil(np.log2(b)).astype(int)
        row = [t,a.min(),np.median(a),a.max(),widths.max(),sum(a>b),sum(change>0),change.max(),0]
        archive.append(' '.join(map(str,row)))
    assert archive==Path(__file__).with_name('patch-restart.txt').read_text().splitlines()


if __name__=='__main__':
    audit()
