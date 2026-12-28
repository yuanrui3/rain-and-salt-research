"""Equal marginal materials, different joint distributions on four branches."""
from itertools import product
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'cancellation'))
import measure as m

BITS=np.array(list(product((0,1),repeat=4)))
RULES={'shared':((0,1,2,3),),'order':((0,1),(2,3)),'action':((0,2),(1,3)),'independent':((0,),(1,),(2,),(3,))}
EPS=1e-12

def mse(x):
    return (x*x).sum(axis=-1).mean()

def close(x,y):
    np.testing.assert_allclose(x,y,atol=EPS,rtol=0)

def joint(scores,p):
    assert p.shape==(16,) and np.all(p>=0)
    close(p.sum(),1)
    close(p@BITS,.5)
    paired=(scores+scores[::-1])/2
    answer=p@scores
    close(answer,p@paired)
    assert paired.min()-EPS<=answer<=paired.max()+EPS
    return answer

def measure(y,a,b):
    assert y.shape==a.shape==b.shape and y.shape[1:3]==(2,2)
    target=m.base.interaction(y)
    base=mse(m.base.interaction(a)-target)
    score=[]
    endpoint=[]
    for v in BITS:
        pred=np.where(v.reshape(1,2,2,1,1),b,a)
        score.append(mse(m.base.interaction(pred)-target)-base)
        endpoint.append(mse(pred-y))
    score=np.array(score)
    endpoint=np.array(endpoint)
    mid=mse((m.base.interaction(a)+m.base.interaction(b))*.5-target)-base
    residual=(b-a).reshape(len(y),4,*y.shape[3:])*np.array([-1,1,1,-1])[None,:,None,None]
    vals={}
    for name,groups in RULES.items():
        p=np.array([all(len({bits[i] for i in g})==1 for g in groups) for bits in BITS],dtype=float)
        assert p.sum()==2**len(groups)
        p/=p.sum()
        vals[name]=joint(score,p)
        close(vals[name],mid+.25*sum(mse(residual[:,g].sum(1)) for g in groups))
        close(joint(endpoint,p),.5*(mse(a-y)+mse(b-y)))
    pairs=(score[:8]+score[::-1][:8])/2
    for j,signs in enumerate(2*BITS[:8]-1):
        close(pairs[j],mid+.25*mse(np.einsum('i,nijk->njk',signs,residual)))
    close(vals['independent'],pairs.mean())
    close(vals['shared'],score[-1]/2)
    close(endpoint+endpoint[::-1],mse(a-y)+mse(b-y))
    return vals,mid,pairs,score

def report():
    data=m.base.inputs()
    fitted=m.trial.fit(*m.trial.training())
    rows={(int(r[1]),*r[2:5]):float(r[12]) for line in (ROOT/'cancellation/results.txt').read_text().splitlines()
          if (r:=line.split())[0]=='cell' and r[1].isdigit()}
    assert len(rows)==16
    print('step predictor channel fit shared order action independent midpoint minimum maximum low high')
    for step in (2,10):
        truth=m.study.material(data[step],'reference')
        predictions=m.forecast(step,data[step])
        for arm in ['WeatherFlag','Combined']:
            p=predictions[arm]
            assert p.shape==(512,2,2)
            a=m.study.material(p,'reference')
            for mode,b in [('table',m.trial.table_surface(p,m.study.IDS,fitted)),('neural',m.study.material(p,'neural'))]:
                for channel,idx in [('normal',slice(3)),('roughness',slice(3,4))]:
                    key=(step,arm,channel,mode)
                    vals,mid,pairs,score=measure(truth[...,idx],a[...,idx],b[...,idx])
                    assert abs(score[-1]-rows[key])<5.1e-15
                    lo,hi=pairs.min(),pairs.max()
                    def witnesses(x):
                        return ','.join(format(i,'04b') for i in np.flatnonzero(abs(pairs-x)<=EPS))
                    print(*key,*(f'{v*1e6:.9f}' for v in [*vals.values(),mid,lo,hi]),witnesses(lo),witnesses(hi))
    print('PASS published changes, endpoint invariance, variance identities and all complementary pairs')
if __name__=='__main__':report()
