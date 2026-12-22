"""Compare the two stored-byte forecasts with endpoint cosine clamping."""
import numpy as np
from arc import integral, SIGNS
from order_score import fit


def score(p,r,angle,indices):
    normals = np.stack([p[:,:,1],p[:,:,0],r[:,:,1],r[:,:,0]],axis=-2)
    x,z = normals[...,0],normals[...,2]
    c,s = np.cos(angle)[:,None,:,None],np.sin(angle)[:,None,:,None]
    a,b = x*c+z*s,z*c-x*s
    clamped = integral(a,b)
    linear = ((a @ SIGNS)**2+(b @ SIGNS)**2)/2
    delta = fit.response(p)-fit.response(r)
    np.testing.assert_allclose(linear,(delta[...,0]**2+delta[...,2]**2)/2,
                               atol=1e-12,rtol=0)
    t = np.pi*((np.arange(8192)+.5)/8192-.5)
    for i in indices:
        for k in (0,31,63):
            local = t-angle[i,k]
            dot = x[i,:,k,:,None]*np.sin(local)+z[i,:,k,:,None]*np.cos(local)
            idle,park,truth_idle,truth_park = np.maximum(dot,0).transpose(1,0,2)
            value = ((idle-park)-(truth_idle-truth_park))**2
            np.testing.assert_allclose(value.mean(1),clamped[i,:,k],atol=2e-6,rtol=0)
    assert clamped.min()>=-1e-12
    return np.stack([clamped,linear],axis=-1).mean((1,2))


def run():
    states = fit.base.inputs()
    offsets = np.stack([uv[:,0]-.5 for uv in fit.base.trial.pairs.coordinates()])
    for step in (2,10):
        y = states[step]
        w,z = fit.inputs(step)
        u,mask = fit.forecast(w,z,y,'uniform',8)
        o,_ = fit.forecast(w,z,y,'ordered',8)
        assert mask.sum()==121
        groups = [np.flatnonzero(mask),np.flatnonzero(~mask),np.arange(512)]
        indices = sorted({int(i) for group in groups for i in group[[0,-1]]})
        ref = fit.material(y,'reference')
        for mode in ('reference','neural'):
            pred = [fit.material(p,mode) for p in (u,o)]
            for bend in (90,0):
                angle = offsets[np.arange(512)%4]*np.radians(bend)
                pair = np.column_stack([score(p,ref,angle,indices) for p in pred])
                means = [pair[group].mean(0) for group in groups]
                np.testing.assert_allclose((121*means[0]+391*means[1])/512,means[2],
                                           atol=1e-12,rtol=0)
                for group,(a,b,c,d) in zip(groups,means):
                    values = a,c,a-c,b-d,(a-c)-(b-d)
                    print(step,mode,bend,len(group),*[f'{v:.12e}' for v in values])


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    print('step material bend nights uniform ordered gain linear difference')
    run()
