"""Exact branch assignments, marginal constraints and polarity controls."""
from fractions import Fraction as F
import numpy as np
import material_choice as c

def tensor(rows):
    return np.asarray(rows,float).reshape(1,2,2,1,-1)

def contrast(row):
    park_w,idle_w,park_c,idle_c=row
    return tuple((b+d)-(a+e) for a,b,d,e in zip(park_w,idle_w,park_c,idle_c,strict=True))

def loss(v,target):
    return sum((a-b)**2 for a,b in zip(v,target,strict=True))

def control(y,a,b):
    for row in (y,a,b):
        c.close(c.m.base.interaction(tensor(row))[0,0],np.asarray(contrast(row),float))
    values,mid,pairs,scores=c.measure(*map(tensor,(y,a,b)))
    target=contrast(y)
    start=loss(contrast(a),target)
    tab=[]
    for code in range(16):
        selected=[b[i] if code&(8>>i) else a[i] for i in range(4)]
        tab.append(loss(contrast(selected),target)-start)
    c.close(scores,list(map(float,tab)))
    for name,indices in [('shared',[0,15]),('order',[0,3,12,15]),('action',[0,5,10,15]),('independent',range(16))]:
        c.close(values[name],float(sum(tab[i] for i in indices)/len(indices)))
    v=tuple((x+z)/2 for x,z in zip(contrast(a),contrast(b)))
    c.close(mid,float(loss(v,target)-start))
    # 0000, 0110, 1011, 1101. Equal marginals, no complement in the support.
    distribution=np.zeros(16)
    support=[0,6,11,13]
    distribution[support]=.25
    assert not set(support)&{15-i for i in support}
    c.close(c.joint(scores,distribution),float(sum(tab[i] for i in support)/4))
    for bad in [np.eye(16)[0],distribution*.5,2*distribution-distribution[::-1]]:
        try:c.joint(scores,bad)
        except AssertionError:continue
        raise AssertionError('invalid joint probabilities accepted')
    return values,pairs

def run():
    z=[(F(0),)]*4
    one=[(F(1),)]*4
    vals,p=control(z,z,one)
    c.close([vals[k] for k in ('shared','order','action','independent')],[0,0,0,1])
    c.close([p[0],p[6]],[0,4])
    # Shared mixing can maximize rather than minimize under a different residual structure.
    alt=[(F(1),),(F(0),),(F(0),),(F(1),)]
    inv=[(1-x,) for x, in alt]
    vals,p=control(alt,alt,inv)
    c.close([p[0],p[6]],[8,4])
    assert p[0]==max(p) and p[6]==min(p)
    u=(F(1),F(0),F(0))
    v=(F(0),F(1),F(0))
    w=(F(0),F(0),F(1))
    d=(F(0),F(3,5),F(4,5))
    baseline=[u,d,v,w]
    assert contrast(baseline)==(-1,F(8,5),F(-1,5))
    c.close(c.m.base.interaction(tensor(baseline[::-1])),c.m.base.interaction(tensor(baseline)))
    c.close(c.m.base.interaction(tensor(baseline)[:,::-1]),-c.m.base.interaction(tensor(baseline)))
    control(baseline,[v,w,w,u],[d,u,v,d])
    print('PASS exact scores, sign orientation, fair asymmetric law, invalid laws and reversal')
if __name__=='__main__':run()
