"""Intercept the calibration input stream and the held-out table independently."""
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch
from pathlib import Path
from hashlib import sha256
import numpy as np
import train,check,ice

HERE=Path(__file__).resolve().parent
PLAN='ebca02f9637ba86015163ecd2e93c272dfc2abe7a07a9da1ab828b1184881025'
TRAIN=(.1,.25,.4,.6,.8,1.)
TEST=(.15,.45,.7,.95)
MODES=('base','linear','procedural','frozen','neural')

def training():
    records=[]
    class Complete(Exception):
        pass
    def features(uv,f,seed):
        x=ice._features(uv,f,seed)
        records.append((seed,f.copy(),uv.copy(),x.copy()))
        return x
    def target(x):
        assert np.array_equal(x,np.vstack([r[3] for r in records]))
        y=ice._target(x)
        assert y.shape==(24576,3) and np.isfinite(y).all()
        raise Complete
    with patch.object(train,'_features',features),patch.object(train,'_target',target):
        try:
            train.fit()
        except Complete:
            return records
    raise AssertionError('target not reached')

def testing():
    records=[]
    original=check.compare
    def compare(uv,seed,model):
        def evaluate(points,state,phase,mask,net,mode):
            assert net is model
            records.append((phase,state,points.copy(),mask,mode))
            return ice.evaluate(points,state,phase,mask,net,mode)
        with patch.object(check,'evaluate',evaluate):
            return original(uv,seed,model)
    with patch.object(check,'compare',compare),redirect_stdout(StringIO()):
        check.check()
    return records

def validate(train_rows,test_rows):
    rng=np.random.Generator(np.random.PCG64(7331))
    it=iter(train_rows)
    for i in range(16):
        for f in TRAIN:
            seed,levels,uv,x=next(it)
            assert seed==i and levels.shape==(256,) and np.all(levels==f)
            assert np.array_equal(uv,rng.uniform(size=(256,2)))
            assert np.array_equal(x[:,8],levels*2-1)
    assert next(it,None) is None
    rng=np.random.Generator(np.random.PCG64(1947))
    it=iter(test_rows)
    points=[]
    for i in range(100,104):
        expected=rng.uniform(size=(4096,2))
        points.append(expected)
        for method in ('reference',*MODES):
            for level in TEST:
                seed,f,uv,mask,mode=next(it)
                assert (seed,f,mode)==(i,level,method)
                assert np.all(np.asarray(mask)==1) and np.array_equal(uv,expected)
    assert next(it,None) is None
    assert set(TRAIN).isdisjoint(TEST)
    assert all(any(a<x<b for a,b in zip(TRAIN,TRAIN[1:])) for x in TEST)
    def keys(rows):
        return {row.tobytes() for uv in rows for row in uv}
    a=keys([r[2] for r in train_rows])
    b=keys(points)
    assert (len(a),len(b))==(24576,16384) and a.isdisjoint(b)
    return points

def independent(uv,seed,model):
    grid=np.tile(uv,(4,1))
    frost=np.repeat(TEST,len(uv))
    def out(mode):
        return ice.evaluate(grid,frost,seed,np.ones(len(grid)),model,mode).reshape(4,len(uv),4)
    t=out('reference')
    result=[]
    for method in MODES:
        q=out(method)
        a,b=q[:,:,:3],t[:,:,:3]
        angle=np.arctan2(np.linalg.norm(np.cross(a,b),axis=2),np.sum(a*b,axis=2))
        def change(x):
            return x[3,:,3]-x[0,:,3]
        result.append([np.degrees(angle.mean()),abs(q[:,:,3]-t[:,:,3]).mean(),
                       abs(change(q)-change(t)).mean()])
    return np.array(result)

def verify(scores,lines):
    rows=[r.split() for r in lines if len(r.split())==5 and r.split()[1] in MODES]
    assert len(rows)==25
    tables=np.concatenate((scores,scores.mean(0,keepdims=True)))
    for i,r in enumerate(rows):
        assert r[:2]==[str(100+i//5) if i<20 else 'all',MODES[i%5]]
        np.testing.assert_allclose(list(map(float,r[2:])),tables[i//5,i%5],rtol=0,atol=5.01e-8)

def main():
    assert __debug__ and sha256((HERE/'CalibrationAuditPlan.md').read_bytes()).hexdigest()==PLAN
    a,b=training(),testing()
    points=validate(a,b)
    model=ice.load_model()
    size=sum(model[k+str(j)].size for k in ('w','b') for j in (1,2,3))
    assert size==915
    scores=np.array([independent(uv,i,model) for i,uv in enumerate(points,100)])
    verify(scores,(HERE/'results.txt').read_text().splitlines())
    print('training combinations rows',len(a),sum(len(r[2]) for r in a))
    print('evaluation combinations unique_uv rows_per_method',len(b)//6,len(points)*4096,len(points)*4096*4)
    print('shared_uv 0 shared_phase 0 shared_level 0 interpolated',len(TEST))
    print('network_parameters',size,'checked_scores',scores.size+scores[0].size)
    print('neural',*(f'{v:.7f}' for v in scores.mean(0)[-1]))

if __name__=='__main__':
    main()
