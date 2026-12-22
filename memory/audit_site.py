"""Check analytic nulls and count negative sites without eigendecomposition."""
import numpy as np
from order_score import fit, ROOT
from ice import DIRECTIONS


def axes():
    bound = 1.38*np.array([.44,.32,.18,.26])@abs(DIRECTIONS)
    assert bound[0]<1.132 and bound[1]<1.064
    # Infer the horizontal direction from the actual unit-frost outputs.
    n = fit.material(np.ones((512,2,2)),'reference')[:4,0,0,:,:2]
    assert np.all(np.linalg.norm(n,axis=-1)>0)
    return n[...,::-1]*[1,-1]/np.linalg.norm(n,axis=-1,keepdims=True)


def negative_count(m):
    # A strictly positive shift turns the threshold into a definiteness test.
    a,b,c = m[:,0,:].T
    d,e = m[:,1,1:].T
    f = m[:,2,2]
    minors = np.array([a,a*d-b*b,a*d*f+2*b*c*e-a*e*e-d*c*c-f*b*b])
    assert np.isfinite(minors).all() and np.all(minors!=0)
    return int(np.any(minors<0,axis=0).sum())


def run():
    rows = (ROOT/'memory/site.txt').read_text().splitlines()[1:]
    saved = {(int(s),mode,int(n)):int(rest[-2]) for s,mode,n,*rest in map(str.split,rows)}
    q = axes()[np.arange(512)%4,None,None,:,:]
    states = fit.base.inputs()
    for step in (2,10):
        y = states[step]
        w,z = fit.inputs(step)
        fits = [fit.forecast(w,z,y,m,8)[0] for m in ('uniform','ordered')]
        same = np.minimum(255,np.floor(z*256))
        same = same[:,0]==same[:,1]
        def normals(p,mode):
            n = fit.material(p,mode)[...,:3]
            if mode=='reference':
                assert np.max(abs(np.sum(q*n[...,:2],axis=-1)))<1e-12
            return n
        target = normals(y,'reference')
        for mode in ('reference','neural'):
            residuals = [np.diff(normals(p,mode)-target,axis=2).squeeze(2) for p in fits]
            for mask in (same,~same,np.ones(512,bool)):
                total = 0
                for j in range(4):
                    indices = mask & (np.arange(512)%4==j)
                    x,t = [r[indices].reshape(-1,64,3).transpose(1,0,2) for r in residuals]
                    gain = (x.transpose(0,2,1)@x-t.transpose(0,2,1)@t)/x.shape[1]
                    total += negative_count(gain+1e-12*np.eye(3))
                assert total==saved.pop((step,mode,mask.sum()))
    assert not saved


if __name__=='__main__':
    run()
    print('PASS slope clipping bounds, analytic null axes and 12 shifted-minor counts')
