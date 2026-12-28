"""Independent rational encoder and scalar nearest-even reconstruction."""
from fractions import Fraction as F
from functools import lru_cache
from collections import Counter
from math import dist
import numpy as np
from drift_order_fixed import code,encode,HERE,predictions,CONFIG
from test_drift_order_folds import rounded,check_row


@lru_cache(None)
def component(x,s,b):
    m = 2**(b-1)-1
    q = round(F(x)*s*m)
    assert code(x,s,b)==q
    return rounded(F(q,s*m),'f')


@lru_cache(None)
def vector(u,v,s,b):
    x,y = component(u,s,b),component(v,s,b)
    t = rounded(rounded(x*x,'f')+rounded(y*y,'f'),'f')
    return tuple(map(float,(x,y,rounded(rounded(1-t,'f'),'f',True))))


for s,b in CONFIG:
    for x in [0.,.5/s,-.5/s,1./s,-1./s]:
        component(x,s,b)
for point,s in [([0,0,-1],1),([.25,0,1],8),([.9,.9,.1],1)]:
    x = np.array([point],float)
    assert encode(x,s,8,*np.unique(x[:,:2],return_inverse=True))==(None,1)
lines = (HERE/'drift-order-fixed.txt').read_text().splitlines()
prior = (HERE/'drift-order-folds.txt').read_text().splitlines()
assert len(lines)==274
totals = {c:Counter() for c in CONFIG}
worst = {c:0 for c in CONFIG}
flips = {c:[] for c in CONFIG}
for k,x,flags in predictions():
    def metrics(y):
        d = (y[:,:,2]-y[:,:,0])-(y[:,:,3]-y[:,:,1])
        energy = np.einsum('ijkl,ijkl->ij',d,d)/16
        return np.sqrt(energy.mean(axis=1)),np.sqrt(energy)<=1e-12
    original,before = metrics(x)
    base = prior[1+5*k].split()
    check_row(' '.join(base),k,'base',*original,flags)
    cells,idx = np.unique(x.reshape(-1,3),axis=0,return_inverse=True)
    for j,c in enumerate(CONFIG):
        s,b = c
        fields = lines[1+8*k+j].split()
        assert list(map(int,fields[:5]))==[k,s,b,2*b,0]
        table = [vector(float(a),float(t),s,b) for a,t,z in cells]
        oracle = np.array(table)[idx.reshape(-1)].reshape(x.shape)
        y,bad = encode(x,s,b,*np.unique(x[...,:2],return_inverse=True))
        assert bad==0 and np.array_equal(y,oracle)
        rms,after = metrics(oracle)
        check_row(' '.join([str(k),'test',*fields[5:10]]),k,'test',*rms,flags)
        error = max(dist(a,t) for a,t in zip(cells,table,strict=True))
        assert abs(float(fields[10])-error)<1e-14
        assert list(map(int,fields[11:]))==[int(z.sum()) for m in
            (after,after & ~before,before & ~after) for z in m]
        if k:
            totals[c][base[5]+fields[8]] += 1
            totals[c]['joint'] += base[6]!=fields[9]
            worst[c] = max(worst[c],error)
            if b!=8 and last==base[5]!=fields[8] and old>error:
                flips[c].append(k)
        last,old = fields[8],error
for c,line in zip(CONFIG,lines[-8:],strict=True):
    row = line.split()
    assert list(map(int,row[:13]))==[*c,0,*[totals[c][a+b] for a in 'LTH' for b in 'LTH'],totals[c]['joint']]
    assert abs(float(row[13])-worst[c])<1e-14
    assert row[-1]==(','.join(map(str,flips[c])) or '-')
