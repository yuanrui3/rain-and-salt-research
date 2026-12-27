"""Independent scalar restarts and per-branch shading from scalar wave tables."""
from math import floor
import numpy as np
from pathlib import Path
from test_patch_normal import scalar,path,smooth
from patch_replay import fixture,load_model,decode,replay,study


def reconstruct(start,bits,kind):
    h,r = start
    if h>=0:
        return h,0.
    x = -h
    if kind=='clip':
        x = min(1.6,x)
    if kind in ('depth','both'):
        step = 1.6/(2**bits-1)
        x = min(1.6,step*floor(.5+x/step))
    if kind in ('rime','both'):
        k = 2**(16-bits)-1
        r = floor(.5+r*k)/k
    return -x,r if x else 0.


def trace(z,e,step):
    direct = replay(z,e,step)
    ref = np.array([[tuple(q),*path(tuple(q),event,step!=0)] for q,event in zip(z,e)]).transpose(1,0,2)
    np.testing.assert_allclose(ref,direct,rtol=0,atol=1e-10)
    codes = np.array([[(floor(.5+255*smooth(-h/1.25)),floor(.5+216.75*r*smooth(-h/1.6)))
                       for h,r in row] for row in ref])
    np.testing.assert_array_equal(study.SURFACE.packed(direct)[...,[0,2]],codes)
    return ref,codes


def check():
    rows = iter(Path(__file__).with_name('patch-replay.txt').read_text().splitlines())
    model = load_model()
    z,_,events = fixture(model)
    assert next(rows).split()==['starts',str(len(z)),str(sum(z[:,0]<=-1.6)),str(sum(z[:,0]>=0))]
    bases = [np.concatenate([scalar(model,m,p) for p in (100,0,142,251)],axis=1)
             for m in ('neural','reference')]
    cache = {}
    def pixel(m,c,f):
        key = m,c,f
        if key not in cache:
            g = smooth((c/255-.04)/.9)
            v = bases[m][f]*g
            x,y = .14*v[:,0],.14*v[:,1]
            n = np.column_stack((x,y,np.ones_like(x)))/np.sqrt(1+x*x+y*y)[:,None]
            a = .09+.42*g*f/255+.16*v[:,2]
            cache[key] = np.trunc(255*a+.5),np.trunc(127.5*(n+1)+.5)
        return cache[key]
    for name in ('thaw','cold'):
        for step in (0,10):
            u,a = trace(z,events[name],step)
            for bits in (8,9):
                for kind in ('clip','rime','depth','both'):
                    w = np.array([reconstruct(q,bits,kind) for q in z])
                    np.testing.assert_allclose(w,decode(z,bits,kind),rtol=0,atol=1e-14)
                    v,b = trace(w,events[name],step)
                    row = next(rows).split()
                    assert row[:4]==[name,str(step),str(bits),kind]
                    values = []
                    delta = abs(a-b)
                    for times in (slice(1),slice(1,None)):
                        peak = delta[times].max(axis=0)
                        flags = (u[times,:,0]<0)!=(v[times,:,0]<0)
                        values.extend([*peak.max(axis=0),sum(peak.max(axis=1)>1),sum(flags.any(axis=0))])
                    for m in range(2):
                        results = []
                        for j in range(len(z)):
                            high = [0,0]
                            for c,f,d,h in set(map(tuple,np.column_stack((a[1:,j],b[1:,j])))):
                                if (c,f)!=(d,h):
                                    for k,(x,y) in enumerate(zip(pixel(m,c,f),pixel(m,d,h))):
                                        high[k] = max(high[k],abs(x-y).max())
                            results.append(high)
                        values.extend([*np.max(results,axis=0),sum(max(x)>1 for x in results)])
                    bad = np.where(delta[1:].max(axis=2)>1)
                    if len(bad[0]):
                        t,j = bad[0][0]+1,bad[1][0]
                        values.extend([t,j,*u[t,j],*v[t,j],*a[t,j],*b[t,j]])
                    np.testing.assert_allclose(list(map(float,row[4:])),values,atol=1e-9,rtol=0)
    assert not list(rows)


if __name__=='__main__':
    check()
