"""Reverse greedy and scalar heat oracle for capped crossing error."""
from math import ceil
from pathlib import Path
import numpy as np
from patch_guard import fixture,load_model,N,GRID
from test_patch_timing import crossing
from cell import advance


def reverse(times,minute,tol):
    left = GRID.copy()
    for d in (1,2,3):
        good = (times[...,d:]-times[...,:-d]).max(axis=(0,1))<=tol+1e-7
        if minute is not None:
            good &= minute[d:]==minute[:-d]
        left[d:] -= good
    k,i = 0,N-1
    while i>=0:
        i = left[left[i]]-1
        k += 1
    return k


def check():
    events = fixture(load_model())[2]['thaw']
    raw = np.array([[crossing((-(1600+i)/1000,0.),e) for i in range(N)] for e in events])
    held = np.ceil(raw/10)*10
    minute = np.minimum(185,np.ceil(raw/60)).sum(axis=0)
    rows = iter((Path(__file__).parent/'patch-slack.txt').read_text().splitlines())
    assert next(rows).split()==['endpoint',str((raw==11040).sum()),str((held==11040).sum())]
    t = 1000*np.minimum([raw,held],11040)
    for label,times in [('continuous',t[:1]),('held',t[1:]),('joint',t)]:
        for mode,m in [('free',None),('minute',minute)]:
            for bits in (11,12,13):
                name,kind,b,a,*rest = next(rows).split()
                assert (name,kind,int(b))==(label,mode,bits)
                if a=='infeasible':
                    assert reverse(times,m,11040000)==int(rest[0])>2**bits
                    continue
                tol = int(a)
                k,before,i,r,s,j,error = rest
                i,r,s,j = map(int,(i,r,s,j))
                assert reverse(times,m,tol)==int(k)<=2**bits
                assert abs(i-r)<=3 and (m is None or m[i]==m[r])
                if tol:
                    assert reverse(times,m,tol-1)==int(before)>2**bits
                    u,v = sorted(times[s,j,[i,r]])
                    assert abs(v-u-float(error))<1e-7 and tol-1<v-u<=tol
                    step = 10 if label=='held' or s else 0
                    f = np.tile(events[j],(2,1))
                    f[:,2] = (u+v)/2000 if not step else u/1000
                    z = np.array([[-(1600+x)/1000,1.] for x in sorted([i,r])])
                    np.testing.assert_array_equal(advance(z,f,step)[:,0]<0,[False,True])
                else:
                    assert before=='-' and float(error)==0
    assert not list(rows)


if __name__=='__main__':
    check()
