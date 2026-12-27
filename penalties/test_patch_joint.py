"""Invert frost thresholds and traverse coverage rows using scalar waves."""
from pathlib import Path
from math import asin,sin
import numpy as np
from test_patch_normal import scalar,smooth
from patch_shade import study,load_model,evaluate,UV
from patch_joint import ceilings


def inverse(y):
    return .5+sin(asin(2*y-1)/3)


def check_domain():
    thresholds = np.array([0.]+[1.6*inverse((f-.5)/216.75) for f in range(1,218)])
    minimum = np.array([255*smooth(x/1.25) for x in thresholds])
    assert abs(minimum+.5-np.round(minimum+.5)).min()>1e-9
    mask = np.arange(256)[:,None]>=np.floor(minimum+.5)
    np.testing.assert_array_equal(mask.sum(axis=1)-1,ceilings())
    c,f = np.where(mask)
    lower = np.array([1.25*inverse(max(0,(i-.5)/255)) for i in range(256)])
    upper = np.r_[lower[1:],1.6]
    x = (np.maximum(lower[c],thresholds[f])+upper[c])/2
    scale = np.array([216.75*smooth(t/1.6) for t in x])
    r = (np.maximum(f-.5,0)+np.minimum(f+.5,scale))/(2*scale)
    assert np.all((r>0)&(r<1))
    states = np.column_stack((-x,r))
    packed = study.SURFACE.packed(states)
    np.testing.assert_array_equal(packed[:,[0,2]],np.column_stack((c,f)))
    return mask


def scan(model,mode,phase,mask):
    basis = scalar(model,mode,phase)
    def shade(c):
        g = smooth((c/255-.04)/.9)
        dx,dy,d = (basis*g).transpose(2,0,1)
        x,y = .14*dx,.14*dy
        v = np.stack((x,y,np.ones_like(y)),axis=-1)/np.sqrt(1+x*x+y*y)[:,:,None]
        a = .09+.42*g*(np.arange(218)/255)[:,None]+.16*d
        return np.dstack((255*a,127.5*(1+v)))
    steps = [(1,0),(1,1),(1,-1),(0,1)]
    stats = np.zeros((4,2,6))
    first = []
    a = shade(0)
    for c in range(256):
        b = shade(c+1) if c<255 else None
        for k,(dc,df) in enumerate(steps):
            if c+dc>255:
                continue
            f = np.arange(max(-df,0),min(218,218-df))
            x,y = a[f],(b if dc else a)[f+df]
            p,q = abs(np.trunc(.5+x)-np.trunc(.5+y)),abs(x-y)
            valid = mask[c,f]&mask[c+dc,f+df]
            bad = (p>1).any(axis=2)
            if (valid&bad.any(axis=1)).any():
                i,j = np.argwhere(valid[:,None]&bad)[0]
                first.append((k,c,f[i],j))
            for group,m in enumerate([np.ones_like(valid),valid]):
                if not m.any():
                    continue
                row = stats[k,group]
                row[0] += m.sum()
                row[1] += bad[m].any(axis=1).sum()
                high = [t[m].max(axis=(0,1)) for t in (p,q)]
                row[2:] = np.maximum(row[2:],[v for z in high for v in (z[0],max(z[1:]))])
        a = b
    if first:
        k,c,f,j = min(first)
        dc,df = steps[k]
        z = evaluate(UV[[j,j]],np.array([f,f+df])/255,phase,
                     np.array([smooth((i/255-.04)/.9) for i in (c,c+dc)]),model,mode)
        packed = np.floor(z*[127.5,127.5,127.5,255]+[128,128,128,.5])
        assert abs(packed[0]-packed[1]).max()>1
        first = [mode,str(phase),*map(str,(dc,df,c,f,j))]
    return steps,stats,first


def check():
    mask = check_domain()
    model = load_model()
    rows = iter(Path(__file__).with_name('patch-joint.txt').read_text().splitlines())
    witness = []
    for mode in ('neural','reference'):
        for phase in (100,0,142,251):
            steps,stats,first = scan(model,mode,phase,mask)
            witness = witness or first
            for step,groups in zip(steps,stats):
                for group,values in zip(('all','admitted'),groups):
                    row = next(rows).split()
                    assert row[:5]==[mode,str(phase),*map(str,step),group]
                    np.testing.assert_allclose(list(map(float,row[5:])),values,atol=1e-9,rtol=0)
    if witness:
        assert next(rows).split()==['first',*witness]
    assert not list(rows)


if __name__=='__main__':
    check()
