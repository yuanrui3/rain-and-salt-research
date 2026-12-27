"""Scalar endpoint interpolation and minimum-prefix dynamic programming."""
from pathlib import Path
from statistics import median
from math import floor
import numpy as np
from patch_bits import fixture,load_model,MODES,family,trajectory,solve,TOL
from test_patch_witness import bracket
from test_patch_return import path,smooth,scalar


def reconstruct(state,event,grid,rows,y,bases):
    count,a,b,_ = bracket(state)
    assert len(grid)==count and (grid[0],grid[-1])==(a,b)
    expected = {state[1]}|{j/65535 for j in range(round(a*65535)-1,round(b*65535)+2)
                           if a<=j/65535<=b}
    assert list(grid)==sorted(expected)
    lo = list(path((state[0],a),event,False))
    hi = list(path((state[0],b),event,False))
    weight = (grid-a)/(b-a) if b>a else grid*0
    changes = {0}
    for t,((h,r),(k,s)) in enumerate(zip(lo,hi)):
        assert h==k and s>=r
        gate = smooth((floor(255*smooth(-h/1.25)+.5)/255-.04)/.9)
        den = 216.75*smooth(-h/1.6)
        codes = np.trunc(.5+den*(r+weight*(s-r))).astype(int)
        changes.update(1+np.flatnonzero(np.diff(codes)))
        actual = y[:,32*t:32*t+32]
        table = np.trunc(.5+255*(.09+gate*bases)).astype(np.uint8)
        np.testing.assert_array_equal(table[codes[rows]],actual)
    assert sorted(changes)==list(rows)


def audit(grid,rows,y,t,messages,bits):
    # Each end has a suffix of feasible starts. Prefix cost cannot decrease
    # with prefix length, so its earliest feasible start minimizes the cost.
    j = 0
    cost = [0]
    for i in range(len(rows)):
        while (y[i]-y[j]).max()>2*t:
            j += 1
        cost.append(1+cost[j])
    assert cost[-1]==messages
    if t==0:
        assert messages==1+int(np.any(y[1:]!=y[:-1],axis=1).sum())
    # Check all occupied bins at the minimum and just below. Splitting
    # a feasible bin cannot hurt. A failure at 16 rejects all coarser bins.
    for b in (bits-1,bits):
        if not 0<=b<=16:
            continue
        cuts = np.minimum(np.ldexp(grid,b).astype(int),2**b-1)
        left = np.r_[0,np.flatnonzero(np.diff(cuts))+1]
        right = np.r_[left[1:]-1,len(grid)-1]
        index = np.cumsum(np.isin(np.arange(len(grid)),rows))-1
        largest = 0
        for u,v in zip(index[left],index[right]):
            if u!=v:
                largest = max(largest,int((y[v]-y[u]).max()))
        assert (largest<=2*t)==(b==bits)


def check():
    model = load_model()
    z,_,events = fixture(model)
    bases = np.column_stack([scalar(model,m,100) for m in MODES])
    results = {t:[] for t in TOL}
    for q,e in zip(z,events['cold']):
        grid = family(q)
        rows,y = trajectory(q,e,grid,model)
        reconstruct(q,e,grid,rows,y,bases)
        for t,(n,b) in zip(TOL,solve(grid,rows,y),strict=True):
            audit(grid,rows,y,t,n,b)
            results[t].append((n,b))
    output = []
    for t,stats in results.items():
        sizes = [n for n,b in stats]
        known = [b for n,b in stats if b<17]
        savings = sum((n-1).bit_length()<b<17 for n,b in stats)
        output.append([t,min(sizes),float(median(sizes)),max(sizes),(max(sizes)-1).bit_length(),
                       float(median(known)),max(known),len(stats)-len(known),savings])
    assert [' '.join(map(str,r)) for r in output]==Path(__file__).with_name('patch-bits.txt').read_text().splitlines()


if __name__=='__main__':
    check()
