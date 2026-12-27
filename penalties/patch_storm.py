"""Hold coverage known during a counterfactual probe of one endpoint."""
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from patch_transfer import N,P,MODES,evaluate,UV,load_model
import study

SITES = {'clean':(0,),'shared':(2,14),'local':(1,12,14,15)}
FULL = tuple(range(P))


def source():
    with redirect_stdout(StringIO()):
        ref = study.inputs()[2].reshape(328,2)
    packed = study.SURFACE.packed(ref)
    u = np.clip((packed[:,0]/255-.04)/.9,0,1)
    return ref,u*u*(3-2*u),packed[:,2].astype(int)


def table(gate,mode,model):
    x = np.arange(N)
    r = evaluate(np.tile(UV,(N,1)),np.repeat(x/255,P),100,gate,model,mode)[:,3]
    z = np.floor(255*r+.5).astype(int).reshape(N,P)
    assert z.min()>0 and z.max()<255
    return z[np.stack((x,np.maximum(x-1,0),np.minimum(x+1,N-1)),axis=1)]


def possible(d,key):
    if key=='clean':
        return (d==0).all(axis=(-2,-1))
    same = (d==d[...,:1,:]).all(axis=(-2,-1)) if key=='local' else (d==d[...,:1,:1]).all(axis=(-2,-1))
    return same & (np.abs(d)<=2).all(axis=(-2,-1))


def calculate(tables,gates,codes,key,sites):
    actual = np.stack([tables[g][x] for g,x in zip(gates,codes)])
    matrix = np.stack([possible((tables[g]-y)[...,sites],key) for g,y in zip(gates,actual)])
    assert matrix[np.arange(len(codes)),codes].all()
    paired = possible((actual[::2]-actual[1::2])[...,sites],key)
    return matrix,paired


def main():
    _,rc,codes = source()
    model = load_model()
    different = codes[::2]!=codes[1::2]
    groups = [rc==0,(rc>0)&(rc<1),rc==1]
    print('zero partial full',*(int(x.sum()) for x in groups),'different',int(different.sum()))
    for mode in MODES:
        tables = {g:table(g,mode,model) for g in set(rc)|{1.}}
        for gate,gates in [('original',rc),('unit',np.ones_like(rc))]:
            for key,sparse in SITES.items():
                for size,sites in [('sparse',sparse),('full',FULL)]:
                    m,p = calculate(tables,gates,codes,key,sites)
                    distance = (m*np.abs(np.arange(N)-codes[:,None])).max(axis=1)
                    ambiguous = distance>0
                    group = [v for a in groups for v in (ambiguous[a].sum(),distance[a].max(initial=0))]
                    print(mode,gate,key,size,*group,*np.bincount(ambiguous.reshape(-1,2).sum(axis=1),minlength=3),
                          (p&different).sum(),flush=True)


if __name__=='__main__':
    main()
