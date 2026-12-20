"""Exploratory single-tile storage illustration. No game content or benchmark holdouts."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'materials'))
from ice import evaluate

grid = (np.arange(128)+.5)/128
uv = np.array(np.meshgrid(grid,grid)).reshape(2,-1).T
def ref(f):
    return np.stack([evaluate(uv,v,72813,1.,mode='reference') for v in f])

def metrics(name, size, out):
    n = out[:,:,:3]
    assert np.isfinite(out).all() and np.all(np.linalg.norm(n,axis=-1)>0)
    n /= np.linalg.norm(n,axis=-1,keepdims=True)
    deg = np.degrees(np.arccos(np.clip((n*target[:,:,:3]).sum(-1),-1,1)))
    check = np.degrees(2*np.arcsin(np.linalg.norm(n-target[:,:,:3],axis=-1)/2))
    assert abs(np.percentile(check,95)-np.percentile(deg,95))<1e-9
    e = abs(out[:,:,3]-target[:,:,3])
    print(name, size, f'{np.percentile(deg,95):.8f}', f'{np.percentile(e,95):.8f}')

print('method bytes angle_p95_deg roughness_p95')
y = ref(np.arange(16)/15)
f = (np.arange(15)+.5)/15
target = ref(f)
for indices in (list(range(16)),[0,5,10,15],[0,7,15]):
    count = len(indices)
    samples = y[indices]
    code = np.rint((samples+np.array([1,1,1,0]))*np.array([127.5]*3+[255])).astype('u1')
    data = code/np.array([127.5]*3+[255])-np.array([1,1,1,0])
    pos = np.interp(f,np.array(indices)/15,np.arange(count))
    lo = np.floor(pos).astype(int)
    t = (pos-lo)[:,None,None]
    metrics('direct'+str(count),code.nbytes,(1-t)*data[lo]+t*data[lo+1])
flat = y.reshape(16,-1)
mean = flat.mean(0)
u,s,v = np.linalg.svd(flat-mean,full_matrices=False)
np.testing.assert_allclose((u*s)@v+mean,flat,rtol=0,atol=1e-12)
for c in (1,2,3,4,6):
    fields = np.vstack([mean,v[:c]])
    scale = abs(fields).max(1)
    code = np.rint(127*fields/scale[:,None]).clip(-127,127).astype('i1')
    fields = code*scale[:,None]/127
    weights = (u[:,:c]*s[:c]).astype(np.float16)
    coef = weights.astype(float)
    out = (fields[0]+(coef[1:]+coef[:-1])*.5@fields[1:]).reshape(target.shape)
    metrics('rank'+str(c),code.nbytes+weights.nbytes+scale.nbytes,out)
