"""Precision sensitivity of the fixed registered grid. No new material fits."""
from hashlib import sha256
import numpy as np
from drift_order import surface, coordinates, classify, scores, TOL, HERE

PLAN = '8af2b56192a89f32f718e2ce15b5f2eb1cebcfbed755931896145363d54d3ebf'


def candidates():
    z = np.arange(218)/255.
    for mode in ('reference','neural'):
        bank = surface.material(z,np.ones_like(z),mode)
        for width,dtype in [(32,np.float32),(16,np.float16)]:
            decoded = bank.astype(dtype).astype(np.float64)
            norms = np.linalg.norm(decoded[:,:,:3],axis=2,keepdims=True)
            assert norms.min()>0
            yield mode,width,'roughness',bank[:,:,3:],decoded[:,:,3:]
            yield mode,width,'normal',bank[:,:,:3],decoded[:,:,:3]
            yield mode,width,'renormalized',bank[:,:,:3],decoded[:,:,:3]/norms


def evaluate():
    ki = coordinates()
    for mode,width,name,src,dst in candidates():
        eps = np.sqrt(np.mean(np.sum((src-dst)**2,axis=-1),axis=1)).max()
        a,b,c = scores(src,ki)
        x,y,z = scores(dst,ki)
        for label,u,v in [('B',a-b,x-y),('C',a-c,x-z)]:
            safe = abs(abs(u)-TOL)>8*eps+1e-15
            assert abs(v-u).max()<=8*eps+1e-15
            old,new = classify(u),classify(v)
            np.testing.assert_array_equal(old[safe],new[safe])
            counts = np.bincount((old+1)*3+new+1,minlength=9)
            yield mode,width,name,label,eps,safe,counts,u,v


if __name__=='__main__':
    assert __debug__ and sha256((HERE/'DriftOrderStoragePlan.md').read_bytes()).hexdigest()==PLAN
    print('mode bits output comparison epsilon certified AA AT AR TA TT TR RA RT RR')
    for mode,width,name,label,eps,safe,counts,u,v in evaluate():
        print(mode,width,name,label,f'{eps:.12e}',int(safe.sum()),*counts)
