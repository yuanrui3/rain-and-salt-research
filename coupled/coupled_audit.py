"""Independent reconstruction of the published weather and appearance scores."""
from pathlib import Path
from hashlib import sha256
from itertools import product
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'materials'))
from ice import evaluate,load_model

PLAN='d10f7f698e88267e75d21af608fc2cf1d9c0cd017337712a73394068d6b37fa2'
METHODS=('finer','fine','coarse','unordered','ordered','stream')
MODES=('base','procedural','neural')
METRICS=('idle roughness MAE','idle normal degrees','order error','action error')

def indices(data):
    labels=['train']*512+['test']*128+['longer']*128
    seen={}
    if data['wet_first'].dtype!=np.dtype(bool):
        raise ValueError('order flag')
    for k,(group,first,split) in enumerate(zip(data['group'],data['wet_first'],data['split'],strict=True)):
        if not isinstance(group,np.integer) or group<0 or group>=768 or labels[group]!=split:
            raise ValueError('split membership')
        if (group,first) in seen:
            raise ValueError('duplicate branch')
        seen[group,first]=k
    if len(seen)!=1536:
        raise ValueError('missing branch')
    return np.array([[seen[g,True],seen[g,False]] for g in range(768)])

def sites():
    grid=np.array(list(product(range(8),repeat=2)))
    return (grid+np.random.default_rng(8261).uniform(size=(4,64,2)))/8

def fields(data,ids,rows,method,mode,weights):
    intensity=data[method]
    assert intensity.shape==(1536,3) and np.all(np.isfinite(intensity))
    result=np.empty((2,2,128,64,4))
    for phase,uv in enumerate(sites()):
        at=ids%4==phase
        for branch in range(2):
            for decision in (1,2):
                f=intensity[rows[at,branch],decision]
                y=evaluate(np.tile(uv,(len(f),1)),np.repeat(f,64),100+phase,1.,weights,mode)
                result[branch,decision-1,at]=y.reshape(-1,64,4)
    assert np.isfinite(result).all() and np.max(abs(np.linalg.norm(result[...,:3],axis=-1)-1))<1e-12
    if method=='unordered':
        assert np.array_equal(result[0],result[1])
    return result

def metrics(p,t):
    n=p[:,1,...,:3]
    m=t[:,1,...,:3]
    angles=np.degrees(np.arctan2(np.linalg.norm(np.cross(n,m),axis=-1),(n*m).sum(axis=-1)))
    def terms(v):
        r=v[...,3]
        return r[:,1],r[0,1]-r[1,1],r[:,1]-r[:,0]
    a,b,c=[abs(i-j) for i,j in zip(terms(p),terms(t),strict=True)]
    return np.stack((a.mean((0,2)),angles.mean((0,2)),b.mean(1),c.mean((0,2))),axis=-1)

def reduce_draws(values,picks):
    n=len(values)
    assert picks.ndim==2 and picks.shape[1]==n and len(picks)>1
    multiplicity=np.array([np.bincount(row,minlength=n) for row in picks])
    assert multiplicity.shape==(len(picks),n) and (multiplicity.sum(axis=1)==n).all()
    ordered=np.sort(multiplicity@values/n,axis=0)
    def endpoint(k):
        j,f=divmod(k*(len(picks)-1),40)
        return ((40-f)*ordered[j]+f*ordered[j+1])/40
    return np.stack((values.mean(0),endpoint(1),endpoint(39)),axis=1)

def interval(values):
    assert values.shape==(128,4)
    return reduce_draws(values,np.random.default_rng(5517).integers(128,size=(5000,128)))

def check(data):
    lookup=indices(data)
    archive=(HERE/'results.txt').read_text()
    weights=load_model()
    scores=[]
    for split,start in [('test',512),('longer',640)]:
        ids=np.arange(start,start+128)
        rows=lookup[ids]
        section=archive.split(split+': 128 pairs')[1].split('longer:')[0]
        records=iter(section.splitlines()[2:])
        truth=fields(data,ids,rows,'finer','reference',weights)
        comparison={}
        for method,mode in product(METHODS,MODES):
            sample=fields(data,ids,rows,method,mode,weights)
            x=metrics(sample,truth)
            comparison[method,mode]=x
            assert next(records).split()==[method,mode,*[f'{v:.7f}' for v in x.mean(0)]]
            scores.append(x)
        for a,b in [(('stream','neural'),('coarse','neural')),(('finer','neural'),('finer','procedural'))]:
            assert next(records).startswith('/'.join(a)+' minus '+'/'.join(b)+'.')
            result=interval(comparison[a]-comparison[b])
            for name,(mean,lo,hi) in zip(METRICS,result,strict=True):
                assert next(records).split()==[*name.split(),f'{mean:+.7f}',f'[{lo:+.7f},',f'{hi:+.7f}]']
                assert lo<=hi
    return np.array(scores)

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'CoupledAuditPlan.md').read_bytes()).hexdigest()==PLAN
    with np.load(ROOT/'dynamics/predictions.npz',allow_pickle=False) as raw:
        values=check(dict(raw))
    assert values.shape==(36,128,4)
    print('PASS 36 rows and 16 paired interval rows at seven decimal places')
