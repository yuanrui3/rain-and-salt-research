"""Constrained solves, unit impulses and chronological reconstruction."""
from contextlib import redirect_stdout
from functools import lru_cache
from io import StringIO
from pathlib import Path
import numpy as np
import sweep_joint as m


@lru_cache(None)
def solve(times,branch,drop):
    # Branch-major ordering, with an explicit missing-read constraint.
    eye = np.eye(16)
    total = np.kron(np.eye(4),np.ones(4))
    time = np.kron(np.eye(4),times)
    shared = np.kron(np.array([-1,1,1,-1]),np.eye(4))
    A = np.vstack([total,time,eye[4*branch+drop]])
    rhs = np.r_[np.ones(4),np.zeros(5)]
    out = []
    for i in range(3):
        C = np.vstack([A,shared]) if i==2 else A
        y = np.r_[rhs,np.zeros(4)] if i==2 else rhs
        G = eye+shared.T @ shared if i==1 else eye
        # Minimum norm in transformed coordinates using SVD. Redundant
        # equalities at the shared-only endpoint are intentional.
        inv = np.linalg.inv(np.linalg.cholesky(G).T)
        x = inv @ np.linalg.lstsq(C @ inv,y,rcond=1e-12)[0]
        np.testing.assert_allclose(C @ x,y,atol=2e-13,rtol=0)
        assert x.min()>-1e-13
        # One independent feasible direction for an objective comparison.
        _,s,V = np.linalg.svd(C,full_matrices=True)
        assert np.count_nonzero(s>1e-12)<16
        alt = x+.001*V[-1]
        assert np.linalg.norm(C @ alt-y)<1e-12 and alt.min()>-1e-13
        assert alt @ G @ alt>x @ G @ x
        out.append(x)
    return np.array(out)


@lru_cache(None)
def oracle(d):
    sol = np.empty((3,4,4,4,4,4))
    for j in range(4):
        times = tuple((-3,-1,1,3)[row[j]] for row in d)
        for a in range(4):
            for k in range(4):
                sol[:,a,k,:,:,j] = solve(times,a,k).reshape(3,4,4)
    return sol


def validate():
    stack = []
    private = np.eye(16).reshape(16,4,4)
    common = np.tile(np.eye(4)[:,None,:],(1,4,1))
    probes = np.concatenate([private,common])
    for _,d in m.designs():
        w = m.table(d)
        np.testing.assert_allclose(w,oracle(d),atol=2e-13,rtol=0)
        assert w.min()>=0
        t = 2*np.array(d)-3
        np.testing.assert_allclose((w*t).sum(axis=4),0,atol=1e-14)
        response = np.einsum('ibk,ladbkj->iladbj',probes,w)
        e = response[:,:,:,:,2]-response[:,:,:,:,3]-response[:,:,:,:,0]+response[:,:,:,:,1]
        stack.append([(v*v).sum(axis=0).mean(axis=(1,2,3)) for v in (e[:16],e[16:])])
    observed = np.mean(stack,axis=0).T
    expected = np.array([m.coefficients(l) for l in m.MIX],float)
    np.testing.assert_allclose(observed,expected,rtol=0,atol=1e-13)
    return observed


def check(data,values,avg,peak,gaps,observed):
    reference = data[2,0]-data[3,0]-data[0,0]+data[1,0]
    direct,common = [],[]
    for _,d in m.designs():
        frames = np.zeros((4,4,4,16))
        for k,order in enumerate(d):
            for t in range(4):
                j = order.index(t)
                frames[:,k,j] = data[:,1+t,j]
        for k in range(4):
            kept = np.delete(frames,k,axis=1).mean(axis=1)
            common.append(np.mean((kept[2]-kept[3]-kept[0]+kept[1]-reference)**2))
        y = np.einsum('ladbkj,bkji->ladbji',oracle(d),frames)
        delta = y[:,:,:,2]-y[:,:,:,3]-y[:,:,:,0]+y[:,:,:,1]-reference
        direct.append(np.mean(delta**2,axis=(-2,-1)))
    direct = np.array(direct)
    np.testing.assert_allclose(direct,values,atol=2e-18,rtol=1e-8)
    means = direct.mean(axis=(0,2,3))
    np.testing.assert_allclose(means,avg,atol=2e-18,rtol=1e-9)
    np.testing.assert_allclose(np.sqrt(direct.max(axis=(0,2,3))),peak,atol=1e-13,rtol=0)
    equal = means+1e-8*observed.sum(axis=1)
    shared = means+1e-8*observed[:,1]
    np.testing.assert_allclose([equal[1]-equal[0],shared[2]-shared[0],shared[2]-np.mean(common)],
                               gaps,rtol=0,atol=2e-18)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    observed = validate()
    out = StringIO()
    with redirect_stdout(out):
        m.report(lambda *args:check(*args,observed))
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('SweepJoint.md').read_text()
