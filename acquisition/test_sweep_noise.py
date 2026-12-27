"""Read and sweep impulses for the three noise slopes."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from itertools import product
from fractions import Fraction as F
import numpy as np
from test_sweep_repair import project
import sweep_noise as m


def basis():
    # Apply all 16 independent impulses and four shared-sweep impulses.
    private = np.eye(16).reshape(16,4,4)
    shared = np.repeat(np.eye(4)[:,None,:],4,axis=1)
    impulses = np.concatenate([private,shared])
    effects = []
    for _,d in m.q.designs():
        repair = project(d)
        for drop,branch in product(range(4),repeat=2):
            keep = np.full(4,1/3)
            keep[drop] = 0
            w = np.full((3,4,4,4),.25)
            w[0,branch] = keep
            w[1] = keep
            w[2,branch] = repair[drop].T
            perturbed = np.einsum('ibk,pbjk->ipbj',impulses,w)
            contrast = perturbed[:,:,2]-perturbed[:,:,3]-perturbed[:,:,0]+perturbed[:,:,1]
            effects.append([(x*x).sum(axis=0).mean(axis=1) for x in (contrast[:16],contrast[16:])])
    observed = np.mean(effects,axis=0).T
    np.testing.assert_allclose(observed,np.array(m.slopes(),float),rtol=0,atol=1e-13)


def optimal_sets(offset,rate,events):
    # Solve each policy's half-line inequalities separately.
    intervals = {}
    for key,a,b in zip('ACR',offset,rate):
        lo,hi = F(0),None
        for c,d in zip(offset,rate):
            if b==d and a>c:
                hi = F(-1)
            if b<d:
                lo = max(lo,(a-c)/(d-b))
            if b>d:
                edge = (c-a)/(b-d)
                hi = edge if hi is None else min(hi,edge)
        if hi is None or lo<=hi:
            intervals[key] = (lo,hi)
    points = sorted({v for limits in intervals.values() for v in limits if v is not None})
    expected = []
    for t in points:
        at = ''.join(k for k,(l,h) in intervals.items() if l<=t and (h is None or t<=h))
        after = ''.join(k for k,(l,h) in intervals.items() if l<=t and (h is None or t<h))
        expected.append((t,at,after))
    assert expected==events


def check(data,ray,offset,rate,events):
    optimal_sets(offset,rate,events)
    if ray!='private':
        return
    # Reconstruct mean squares without using the per-policy error routines.
    target = data[2,0]-data[3,0]-data[0,0]+data[1,0]
    errors = []
    for _,d in m.q.designs():
        block = np.zeros((4,4,4,16))
        for k,order in enumerate(d):
            for idx in range(4):
                j = order.index(idx)
                block[:,k,j] = data[:,1+idx,j]
        intact = block.mean(axis=1)
        for drop in range(4):
            kept = np.delete(block,drop,axis=1).mean(axis=1)
            weighted = (block*project(d)[drop,:,:,None]).sum(axis=1)
            for branch in range(4):
                z = np.stack([intact,kept,intact])
                z[0,branch] = kept[branch]
                z[2,branch] = weighted[branch]
                residual = z[:,2]-z[:,3]-z[:,0]+z[:,1]-target
                errors.append(np.mean(residual**2,axis=(1,2)))
    assert len(errors)==1248
    np.testing.assert_allclose(np.mean(errors,axis=0),list(map(float,offset)),rtol=1e-10,atol=1e-21)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    basis()
    for x,y in [((0,1,2),(2,1,0)),((0,0,1),(1,1,0)),((0,1,2),(0,0,0))]:
        a,b = tuple(map(F,x)),tuple(map(F,y))
        optimal_sets(a,b,list(m.envelope(a,b)))
    out = StringIO()
    with redirect_stdout(out):
        m.report(check)
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('SweepNoise.md').read_text()
