"""Finite same-save witnesses for a cold continuation."""
from math import floor
import numpy as np
from patch_memory import fixture,study,load_model,MODES,states,pixels,probes,alternatives
from patch_storm import UV,N,P,evaluate


def endpoints(z):
    counts = []
    bounds = []
    grid = np.arange(65536)/65535.
    for h,r in z:
        row = np.array([h,r])
        saved = study.SURFACE.packed(row)
        if h>=0:
            assert r==0
            values = [0.]
        else:
            q = np.column_stack((np.full(len(grid),h),grid))
            mask = (study.SURFACE.packed(q)==saved).all(axis=1)
            u = min(1.,-h/1.6)
            d = u*u*(3-2*u)
            check = np.fromiter((floor(255*(.85*float(x)*d)+.5)==int(saved[2]) for x in grid),bool)
            assert np.array_equal(mask,check)
            values = np.unique(np.append(grid[mask],r))
        counts.append(len(values))
        bounds.append(([h,values[0]],[h,values[-1]]))
    return counts,np.array(bounds)


def verify_mode(model,mode):
    rough = evaluate(np.tile(UV,(N,1)),np.repeat(np.arange(N)/255,P),100,1,model,mode)[:,3].reshape(N,P)
    assert (np.diff(rough,axis=0)>=0).all()
    return np.diff(rough,axis=0).min()


def main():
    model = load_model()
    z,_,events = fixture(model)
    cold = events['cold']
    counts,ends = endpoints(z)
    print('candidates',min(counts),np.median(counts),max(counts),sum(x>1 for x in counts),flush=True)
    packed = study.SURFACE.packed(z)
    start = ends.reshape(-1,2)
    np.testing.assert_array_equal(study.SURFACE.packed(start),np.repeat(packed,2,axis=0))
    path = states(start,np.repeat(cold,2,axis=0),0)
    np.testing.assert_array_equal(path[:,::2,0],path[:,1::2,0])
    assert (path[:,start[:,0]<0,0]<0).all()
    assert (path[:,::2,1]<=path[:,1::2,1]).all()
    for mode in MODES:
        step = verify_mode(model,mode)
        p = probes(start,mode,model)
        np.testing.assert_array_equal(p[:,0],p[:,1])
        np.testing.assert_array_equal(p[:,0],probes(z,mode,model).reshape(len(z),3,P))
        y = pixels(path,mode,model).transpose(1,0,3,2)
        span = y[...,1]-y[...,0]
        assert span.min()>=0
        peak = span.max()
        varied = (span>0).any(axis=(1,2)).sum()
        inv = alternatives(z)['inverse']
        error = np.abs(pixels(states(inv,cold,0),mode,model)-pixels(states(z,cold,0),mode,model)).max()
        print(mode,'slope',f'{step:.12f}','range',varied,len(z)-varied,peak,(peak+1)//2,error)
        i,t,j = np.unravel_index(span.argmax(),span.shape)
        print('witness',i,t+1,j,*[f'{v:.17g}' for v in (z[i,0],*ends[i,:,1])],*packed[i],*y[i,t,j])


if __name__=='__main__':
    main()
