"""Independent central-arc calculation using a two-dimensional Gram matrix."""
import numpy as np
from order_score import fit, ROOT


def audit():
    # At most 45 degrees of frame rotation plus 20 degrees of lamp tilt.
    assert .14*1.5*np.tan(np.radians(65))<1
    archive = (ROOT/'memory/worst_lamp.txt').read_text().splitlines()[1:]
    states = fit.base.inputs()
    uv = np.array(fit.base.trial.pairs.coordinates())
    for step in (2,10):
        w,z = fit.inputs(step)
        y = states[step]
        codes = np.minimum(255,np.floor(256*z))
        same = codes[:,0]==codes[:,1]
        preds = [fit.forecast(w,z,y,m,8)[0] for m in ('uniform','ordered')]
        truth = fit.material(y,'reference')
        for mode in ('reference','neural'):
            samples = [fit.material(p,mode) for p in preds]
            for n in samples+[truth]:
                assert np.all(n[...,2]>0)
                assert np.max(abs(n[...,0]/n[...,2]))<=.21+1e-14
            for bend in (90,0):
                t = np.radians(bend)*(uv[np.arange(len(y))%4,:,0]-.5)
                def plane(n):
                    residue = n-truth
                    delta = residue[:,:,1]-residue[:,:,0]
                    x,h = delta[...,0],delta[...,2]
                    c,s = np.cos(t)[:,None,:],np.sin(t)[:,None,:]
                    return np.stack((c*x+s*h,c*h-s*x),axis=-1)
                u,o = map(plane,samples)
                for group in (same,~same,np.ones(len(y),bool)):
                    row = archive.pop(0).split()
                    assert row[:4]==[str(step),mode,str(bend),str(group.sum())]
                    def gram(p):
                        a = p[group].reshape(-1,2)
                        return a.T @ a/len(a)
                    values,q = np.linalg.eigh(gram(u)-gram(o))
                    angle = np.degrees(np.arctan(q[0,0]/q[1,0]))
                    assert abs(angle)<20
                    assert abs(angle-float(row[5]))<1e-6
                    assert abs(values[0]-float(row[4]))<1e-12
    assert not archive


if __name__=='__main__':
    audit()
    print('PASS 24 central-arc minima and angles without lamp events')
