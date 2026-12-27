"""Replace a saturated reserve by its smallest fully supported depth."""
from patch_replay import np,study,fixture,load_model,render,MODES,states

DEPTH = (1.6,1.61,1.7,2.,3.2,4.8)
RIME = (0.,.5,1.)


def first(mask):
    return np.where(mask.any(axis=0),1+np.argmax(mask,axis=0),185)


def batch(e,step,r):
    z = np.repeat([[-d,r] for d in DEPTH],len(e),axis=0)
    initial = study.SURFACE.packed(z)[:,[0,2]]
    assert (initial==initial[0]).all()
    q = states(z,np.tile(e,(len(DEPTH),1)),step).reshape(184,len(DEPTH),len(e),2)
    codes = study.SURFACE.packed(q)[...,[0,2]].astype(int)
    return q,codes


def compare(q,codes,model):
    cells,inv = np.unique(codes.reshape(-1,2),axis=0,return_inverse=True)
    inv = inv.reshape(codes.shape[:-1])
    tables = [render(cells,m,model) for m in MODES]
    for k,d in enumerate(DEPTH):
        flip = first((q[:,k,:,0]<0)!=(q[:,0,:,0]<0))
        diff = abs(codes[:,k]-codes[:,0])
        out = [(flip<=184).sum(),(diff>1).any(axis=(0,2)).sum(),*diff.max(axis=(0,1))]
        for table in tables:
            x,y = inv[:,0],inv[:,k]
            active = x!=y
            peaks = np.zeros((*x.shape,2),int)
            if active.any():
                delta = abs(table[x[active]]-table[y[active]])
                peaks[active] = np.column_stack((delta[:,:,3].max(axis=1),delta[:,:,:3].max(axis=(1,2))))
            t = first((peaks>1).any(axis=2))
            valid = t<=184
            early = t<flip
            witness = [t.min(),np.argmin(t)] if valid.any() else [-1,-1]
            out.extend([valid.sum(),*peaks.max(axis=(0,1)),*witness,
                        (early&(flip<=184)).sum(),(early&(flip==185)).sum()])
        yield d,out


if __name__=='__main__':
    model = load_model()
    _,_,events = fixture(model)
    for name,e in events.items():
        for step in (0,10):
            for r in RIME:
                for d,values in compare(*batch(e,step,r),model):
                    print(name,step,r,d,*values)
