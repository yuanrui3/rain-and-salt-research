"""Separate continuous and rounded roughness collisions in the reference pairs."""
import numpy as np
from patch_storm import source,study,MODES,N,UV,P,evaluate,load_model


def readings(codes,gates,mode,model):
    idx = np.clip(codes[:,None]+np.array([0,-1,1]),0,N-1)
    r = evaluate(np.tile(UV,(idx.size,1)),np.repeat(idx.ravel()/255,P),100,
                 np.repeat(gates,3*P),model,mode)[:,3]
    return r.reshape(-1,2,3,P)


def tied(r,bits):
    x = np.floor(r*(2**bits-1)+.5)
    return (x[:,0]==x[:,1]).all(axis=(1,2))


def length(pair):
    intervals = []
    for a,b in zip(*pair.reshape(2,-1)):
        x,y = sorted((a*255,b*255))
        for boundary in range(int(x)+1,int(y)+2):
            lo,hi = max(0.,boundary-y),min(1.,boundary-x)
            if lo<hi:
                intervals.append((lo,hi))
    edge,total = 0.,0.
    for a,b in sorted(intervals):
        total += max(0.,b-max(a,edge))
        edge = max(b,edge)
    return 1-total


def summary(a):
    return [f'{x:.10f}' for x in (np.min(a),np.median(a),np.max(a))]


def main():
    ref,g,c = source()
    cover = study.SURFACE.packed(ref)[:,0].reshape(-1,2)
    diff = c[::2]!=c[1::2]
    print('different',diff.sum())
    model = load_model()
    for name,gate in [('actual',g),('unit',np.ones_like(g))]:
        sets = []
        for m in MODES:
            r = readings(c,gate,m,model)
            hit = diff&tied(r,8)
            sets.append(hit)
            print(name,m,'current',sum(diff&tied(r[:,:,:1],8)),'triple',hit.sum(),flush=True)
            if name=='unit':
                assert not hit.any()
                continue
            assert hit.sum()==13
            x = r[hit]
            gaps = np.abs(x[:,0]-x[:,1]).max(axis=(1,2))*255
            spans = np.array([length(v) for v in x])
            zero = np.bincount((g.reshape(-1,2)[hit]==0).sum(axis=1),minlength=3)
            print('gates',*zero,'same_byte',sum(cover[hit,0]==cover[hit,1]))
            print('gap',*summary(gaps),sum(gaps<=1e-10))
            print('precision',*(sum(tied(x,b)) for b in (10,12,16)))
            print('shift',*summary(spans),sum(spans==1))
        print(name,'intersection',sum(sets[0]&sets[1]))


if __name__=='__main__':
    main()
