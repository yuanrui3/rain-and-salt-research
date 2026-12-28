"""Independent accounting of the published lookup comparison."""
import numpy as np
from pathlib import Path
import trial as t

ROOT=Path(__file__).resolve().parents[1]

def score(pred,target):
    def quantities(s):
        a,b=s[:,0],s[:,1]
        idle=s[:,:,1,:,3]
        return idle,a[:,1,:,3]-b[:,1,:,3],idle-s[:,:,0,:,3]
    def avg(x):return x.reshape((len(x),-1)).mean(1)
    u,v=(s[:,:,1,:,:3] for s in (pred,target))
    theta=np.arctan2(np.linalg.norm(np.cross(u,v),axis=-1),(u*v).sum(-1))
    idle,order,heater=[avg(np.abs(i-j)) for i,j in zip(quantities(pred),quantities(target))]
    return np.column_stack([idle,avg(np.rad2deg(theta)),order,heater])

def fixture():
    target=np.zeros((1,2,2,64,4))
    target[...,2]=1
    target[0,:,:,:,3]=np.array([[.25,.75],[.5,.375]])[:,:,None]
    pred=target.copy()
    pred[:,:,:,:32,3]=1-pred[:,:,:,:32,3]
    for fn in [score,t.pairs.errors]:
        np.testing.assert_array_equal(fn(pred,target),[[3/16,0,3/8,5/16]])
    # Independent affine interpolation at knots 0, 23 and distance 2/5 past knot 7.
    x=np.zeros((3,9))
    x[:,0]=[-1,2*7.4/23-1,1]
    x[:,4]=np.sqrt(1-x[:,0]**2)
    x[:,5:8]=1
    x[:,8]=-.25
    a=np.zeros(9)
    a[0]=1
    w=np.zeros((295,3))
    for j in range(24):
        w[55+10*j+9,0]=j*j
        w[55+10*j+8,1]=j
    w[54,2]=2
    np.testing.assert_allclose(t.table_response(x,(a,w)),
      [[0,0,.125],[55,-1.85,.125],[529,-5.75,.125]],rtol=0,atol=1e-10)

def parse(lines):
    out={}
    for i,line in enumerate(lines):
        if line.endswith(': 128 nights'):split=line.split(':')[0]
        if not line.endswith(' neural minus lookup'):continue
        key=split,line.split()[0]
        assert key not in out
        a=lines[i+1:i+4]
        assert [s.split()[0] for s in a]==['mean','2.5%','97.5%']
        v=np.array([s.split()[1:] for s in a],float)
        assert v.shape==(3,4) and np.all(v[1]<v[2])
        out[key]=v
    assert set(out)=={(s,k) for s in ('test','longer') for k in ('finer','coarse','stream')}
    return out

def run():
    fixture()
    lines=(ROOT/'lookup/results.txt').read_text().splitlines()
    archive=parse(lines)
    i=lines.index('stream neural minus lookup')
    for bad in [lines[:i]+lines[i+4:],lines[:i+2]+[lines[i+3].replace('97.5%','2.5%'),lines[i+2].replace('2.5%','97.5%')]+lines[i+4:]]:
        try:parse(bad)
        except AssertionError:continue
        raise AssertionError('invalid rows accepted')
    ix=np.random.default_rng(5517).integers(0,128,(5000,128))
    weights=np.stack([np.bincount(r,minlength=128) for r in ix])/128.
    assert np.all(weights.sum(1)==1)
    model=t.load_model()
    table=t.fit(*t.training())
    worst=0.
    with np.load(ROOT/'dynamics/predictions.npz',allow_pickle=False) as data:
        for split in ('test','longer'):
            use=data['split']==split
            ids=data['group'][use].reshape(128,2)
            assert np.array_equal(ids[:,0],ids[:,1]) and len(set(ids[:,0]))==128
            assert np.all(data['wet_first'][use].reshape(128,2)==[True,False])
            ids=ids[:,0]
            def state(name):return data[name][use,1:].reshape(128,2,2)
            target=t.pairs.surface(state('finer'),ids,'reference',model)
            for key in ('finer','coarse','stream'):
                f=state(key)
                n=score(t.pairs.surface(f,ids,'neural',model),target)
                b=score(t.table_surface(f,ids,table),target)
                # Resample the two methods separately with identical night multiplicities.
                ordered=np.sort(weights@n-weights@b,axis=0)
                low=(ordered[124]+39*ordered[125])/40
                high=(39*ordered[4874]+ordered[4875])/40
                vals=np.stack([n.mean(0)-b.mean(0),low,high])
                err=np.max(abs(vals-archive[split,key]))
                worst=max(worst,err)
                assert err<=5.01e-9,(split,key,err)
                print(split,key,'positive sample means',sum(vals[0]>0),'lower > 0',sum(low>0),'includes zero',np.flatnonzero((low<=0)&(high>=0)).tolist())
    print('PASS 72 values, max absolute difference',worst)
if __name__=='__main__':run()
