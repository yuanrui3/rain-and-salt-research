"""Independent checks for a fixed material location and grouped margins."""
import numpy as np


def verify_appearance(comp, table, prediction, target, scores):
    """Reconstruct normals at registered sites and use atan2 for angle."""
    base = comp.base
    uv = np.array([((i+.5)/4,(j+.5)/4) for i in range(4) for j in range(4)])
    np.testing.assert_array_equal(uv,base.UV)
    anchors = np.tile(uv,(16*2,1))
    for i in (0,31,64,95):
        p, t = (base.packed(z[i]).reshape(-1,3).astype(float)/255
                for z in (prediction,target))
        f, ref = (np.repeat(z[:,2],16) for z in (p,t))
        cover = np.clip((np.repeat(t[:,0],16)-.04)/.90,0.,1.)
        mask = cover**2*(3.-2.*cover)
        goal = base.evaluate(anchors,ref,100,mask,base.MODEL,'reference')
        neural = base.evaluate(anchors,f,100,mask,base.MODEL,'neural')
        fitted = comp.trial.lookup(anchors,f,100,mask,table)
        expected=[]
        for image in (neural,fitted):
            u,v = image[:,:3],goal[:,:3]
            cross = np.linalg.norm(np.cross(u,v),axis=1)
            dot = np.einsum('ij,ij->i',u,v)
            degrees = np.rad2deg(np.arctan2(cross,dot))
            expected.extend((abs(image[:,3]-goal[:,3]).mean(),degrees.mean()))
        np.testing.assert_allclose(scores[i,2:],expected,atol=1e-11,rtol=0)


def check_paired(difference, estimates):
    assert difference.shape == (96,6)
    idx=np.random.default_rng(8361).integers(0,96,(5000,96))
    weights=np.array([np.bincount(a,minlength=96) for a in idx])
    q=np.quantile((weights@difference)/96,[.025,.975],axis=0)
    np.testing.assert_allclose(estimates[0],difference.mean(0),rtol=0,atol=1e-13)
    np.testing.assert_allclose(estimates[1:],q,rtol=0,atol=1e-13)


def check_history(delta, limits):
    """Audit the paired interval using multiplicities of whole storms."""
    assert delta.shape == (96,)
    draws = np.random.default_rng(41904).integers(0, 96, (5000, 96))
    counts = np.array([np.bincount(d, minlength=96) for d in draws])
    q = np.quantile(counts @ delta / 96, [.025, .975])
    np.testing.assert_allclose(limits, q, atol=1e-13, rtol=0)
