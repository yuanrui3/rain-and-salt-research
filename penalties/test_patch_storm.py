"""Reconstruct each reference branch and compare clipped observation sets."""
from patch_storm import source,study,calculate,table,SITES,FULL
from itertools import product
from math import tau,sin,cos,tanh,floor
import numpy as np
from patch_transfer import freeze,target,matches,patterns,UV,MODES,P,N,load_model


def scalar(model,mode,p):
    phases = np.random.default_rng(p).random(4)*tau
    z = np.empty((N,P),float)
    for i,(u,v) in enumerate(UV):
        angles = [tau*(a*u+b*v)+t for (a,b),t in zip(((3.1,1.7),(-1.9,5.7),(7.9,-2.3),(6.4,8.2)),phases)]
        c = list(map(cos,angles))
        s = list(map(sin,angles))
        for x in range(N):
            f = x/255
            if mode=='neural':
                h = s+c+[2*f-1]
                for j in '123':
                    h = [float(b)+sum(float(w)*v for w,v in zip(col,h)) for col,b in zip(model['w'+j].T,model['b'+j])]
                    if j!='3':
                        h = list(map(tanh,h))
                d = h[2]
            else:
                height = .44*c[0]-.32*c[1]+.18*c[2]+.26*c[3]
                d = .68*tanh(3.2*height+1.8*f-.9)+.22*c[2]*s[0]
            z[x,i] = f*(.42+.16*min(1.5,max(-1.5,d)))
    return z



def audit_source():
    ref,gate,codes = source()
    pond = study.obs.pond
    initial,events = pond.generate('train')
    selected = [i for i,r in enumerate(events) if r[3,2] in (1440,1920,2400,2880,3360)]
    assert len(selected)==328
    assert all(i%2==0 and j==i+1 for i,j in zip(selected[::2],selected[1::2]))
    direct = pond.rollout(initial[selected],events[selected,:4],study.obs.solver(10))[:,-1]
    np.testing.assert_array_equal(direct,ref)
    def smooth(x):
        v = max(0,min(1,x))
        return 3*v*v-2*v**3
    for (heat,rime),g,x in zip(direct,gate,codes):
        level = floor(255*smooth(-heat/1.25)+.5)
        assert abs(smooth((level/255-.04)/.9)-g)<1e-12
        assert floor(255*.85*rime*smooth(-heat/1.6)+.5)==x
    return gate,codes


def overlap(a,b,key):
    offsets = [0] if key=='clean' else [-1,0,1]
    hit = None
    for u,v in product(offsets,repeat=2):
        same = np.all((a+u).clip(0,255)==(b+v).clip(0,255),axis=-2)
        if key!='local':
            same = same.all(axis=-1)
        hit = same if hit is None else hit|same
    return hit.all(axis=-1) if key=='local' else hit


def audit():
    rc,codes = audit_source()
    model = load_model()
    for mode in MODES:
        base = scalar(model,mode,100)
        tables = {}
        for g in set(rc)|{1.}:
            u = np.floor((.09+g*base)*255+.5).astype(int)
            rows = np.stack([u,np.vstack([u[:1],u[:-1]]),np.vstack([u[1:],u[-1:]])],axis=1)
            np.testing.assert_array_equal(rows,table(g,mode,model))
            tables[g] = rows
        for gates in (rc,np.ones_like(rc)):
            actual = np.stack([tables[g][x] for g,x in zip(gates,codes)])
            for key,sparse in SITES.items():
                for selected in (sparse,FULL):
                    m,p = calculate(tables,gates,codes,key,selected)
                    assert m[gates==0].all()
                    if selected==FULL:
                        assert not (m&~previous).any() and not (p&~before).any()
                    previous,before = m,p
                    a = actual[...,selected]
                    np.testing.assert_array_equal(overlap(a[::2],a[1::2],key),p)
                    for g in np.unique(gates):
                        targets = gates==g
                        observed,inv = np.unique(a[targets],axis=0,return_inverse=True)
                        valid = overlap(observed[:,None],tables[g][...,selected],key)
                        np.testing.assert_array_equal(valid[inv.reshape(-1)],m[targets])


if __name__=='__main__':
    audit()
