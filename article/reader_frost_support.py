"""Separate scalar frost support from phase and spatial registration."""
from reader_coarse import HERE,ROOT,inputs,sha256,redirect_stdout,StringIO,np
from study import SURFACE,crossfit

PLAN='bf93f36b37f0be3dac54387e8b605923994f223bf36dd200f0f9c8c660263b0a'
ARMS=('coarse','main','both')
GROUPS=('closed','inside','outside')

def data():
    with redirect_stdout(StringIO()):
        x,fold,ref,_,q=inputs()
        q.update(crossfit(x,fold,ref))
    return ref,{k:q[k] for k in ARMS}

def counts(c,active):
    vals=c[active].astype(int)
    assert np.all((vals>=0)&(vals<=255))
    low=10*vals<255
    exact=np.isin(100*vals,255*np.array([10,25,40,60,80,100]))
    return tuple(map(int,((~active).sum(),low.sum(),(~low).sum(),exact.sum())))

def partition(active,table):
    outside=np.zeros(len(active),bool)
    for c in table.values():
        outside|=np.any(active&(10*c.astype(int)<255),axis=1)
    return np.where(~active.any(axis=1),'closed',np.where(outside,'outside','inside'))

def ms(a):
    d=(a[:,2]-a[:,3])-(a[:,0]-a[:,1])
    return np.column_stack([np.mean(d[...,3]**2,axis=1),np.mean(np.sum(d[...,:3]**2,axis=-1),axis=1)])

def score(ref,q):
    p=SURFACE.packed(ref)
    gate=SURFACE.smooth((p[...,0]/255.-.04)/.90)
    active=gate>0
    tab={'reference':p[...,2]}
    losses={}
    for arm in ARMS:
        c=SURFACE.packed(q[arm])[...,2]
        tab[arm+'_early']=c[:,:2]
        tab[arm+'_late']=c[:,2:]
        full=np.tile(gate,(1,2))
        y=SURFACE.material(c/255.,full,'neural')
        assert np.all(y[full==0]==[0,0,1,.09])
        losses[arm]=ms(y)
    assert not losses['coarse'].any()
    return active,tab,partition(active,tab),losses

def main():
    assert __debug__ and sha256((HERE/'ReaderFrostSupportPlan.md').read_bytes()).hexdigest()==PLAN
    active,tab,group,losses=score(*data())
    assert active.shape==(164,2)
    print('source closed below within exact')
    for name,c in tab.items():
        print(name,*counts(c,active))
    print('group pairs main_rough_ms main_normal_ms both_rough_ms both_normal_ms')
    for g in GROUPS:
        ids=group==g
        print(g,ids.sum(),*(f'{v:.12e}' for name in ('main','both') for v in losses[name][ids].sum(0)/164))
    lines=(ROOT/'penalties/weather.txt').read_text().splitlines()
    for arm in ('main','both'):
        for k,name in enumerate(('rough','normal')):
            row,=[r for r in lines if r.startswith('modes '+arm+' '+name+' ')]
            value=f'{np.sqrt(losses[arm][:,k].mean()):.11f}'
            assert value==row.split()[-1]
            print('rms',arm,name,value)

if __name__=='__main__':
    main()
