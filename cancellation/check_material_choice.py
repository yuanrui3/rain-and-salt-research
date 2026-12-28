"""Recompute reported material coupling effects with pairwise endpoint products."""
from pathlib import Path
import numpy as np
import material_choice as c

def parse(text):
    lines=text.splitlines()
    assert lines[0]=='step predictor channel fit shared order action independent midpoint minimum maximum low high'
    assert lines[-1].startswith('PASS published changes')
    rows={}
    for line in lines[1:-1]:
        parts=line.split()
        assert len(parts)==13
        key=tuple(parts[:4])
        assert key not in rows
        rows[key]=np.array(parts[4:11],float)*1e-6,parts[11:]
    assert len(rows)==16
    return rows

def dot(x,y):return np.sum(x*y)/32768

def expected(a,b,y):
    # S is the interaction of endpoint errors under analytic shading.
    e=a-y
    s=(e[:,0,1]+e[:,1,0])-(e[:,1,1]+e[:,0,0])
    changes=b-a
    u=[-changes[:,0,0],changes[:,0,1],changes[:,1,0],-changes[:,1,1]]
    # Bernoulli monomials for four marginally fair switches.
    linear=sum(dot(s,d)+.5*dot(d,d) for d in u)
    cross={(i,j):2*dot(u[i],u[j]) for i in range(4) for j in range(i)}
    def total(prob):
        return linear+sum(prob(i,j)*v for (i,j),v in cross.items())
    independent=total(lambda i,j:.25)
    mixed=[total(lambda i,j:.5 if rule[i]==rule[j] else .25)
           for rule in ['aaaa','aabb','abab']]
    mid=independent-.25*sum(dot(d,d) for d in u)
    cuts={bits:total(lambda i,j:.5 if bits[i]==bits[j] else 0.) for bits in (f'{v:04b}' for v in range(8))}
    lo,hi=min(cuts.values()),max(cuts.values())
    labels=[','.join(k for k in cuts if abs(cuts[k]-t)<=1e-12) for t in [lo,hi]]
    return np.array([*mixed,independent,mid,lo,hi]),labels

def run():
    m=c.m
    text=Path(__file__).with_name('material-choice.txt').read_text()
    rows=parse(text)
    states=m.base.inputs()
    net=m.trial.load_model()
    table=m.trial.fit(*m.trial.training())
    margins=[]
    for step in (2,10):
        y=states[step]
        target=m.study.material(y,'reference')
        m.analytic(y)
        p=m.forecast(step,y)
        for pred in ['WeatherFlag','Combined']:
            z=p[pred]
            a=m.study.material(z,'reference')
            m.analytic(z)
            fields={'neural':m.study.material(z,'neural'),'table':m.trial.table_surface(z,m.study.IDS,table)}
            m.check.verify(z,fields,net,table)
            for name,b in fields.items():
                for channel,idx in [('normal',slice(3)),('roughness',slice(3,4))]:
                    v,w=expected(a[...,idx],b[...,idx],target[...,idx])
                    archived,labels=rows.pop((str(step),pred,channel,name))
                    assert labels==w
                    margins.extend(abs(archived-v))
                    np.testing.assert_allclose(archived,v,atol=1e-15,rtol=0)
    assert not rows
    print('PASS 112 values and both extremizers per row, max discrepancy',max(margins))
if __name__=='__main__':run()
