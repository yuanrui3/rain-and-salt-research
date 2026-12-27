"""Propagate aligned local-restart errors through the two materials."""
from patch_local import MAX,bounds,encode,decode,fixture,study,load_model,np
from patch_speed import weather
from patch_normal import forecast,UV,N,P,MODES,evaluate,states

PHASES = (100,0,142,251)


def pairs(q,e):
    h,r = q
    lo,hi = bounds(h,int(study.SURFACE.packed(q)[2]))
    values = np.r_[np.arange(lo,hi+1)/MAX,r]
    if h>=0:
        assert lo==hi==0 and r==0
        single,gates = forecast(q,e,values[:1])
        raw = np.repeat(single,2,axis=0)
    else:
        raw,gates = forecast(q,e,values)
    cover = study.SURFACE.packed(states(q[None],e[None],0)[:,0])[:,0].astype(int)
    u = np.clip((cover/255-.04)/.9,0,1)
    np.testing.assert_array_equal(gates,u*u*(3-2*u))
    out = {}
    for bits in (5,6):
        index = decode(encode(values,bits,lo,hi),bits,lo,hi)-lo
        replay = raw[index]
        for original in (False,True):
            sl = slice(-1,None) if original else slice(None,-1)
            keys = raw[sl].astype(np.int32)*N+replay[sl]
            edges = np.vstack([np.ones((1,len(cover)),bool),keys[:-1]!=keys[1:]])
            i,t = np.where(edges)
            out[bits,original] = np.unique(cover[t]*(N*N)+keys[i,t])
    return out


def errors(keys,mode,model):
    g,v = divmod(keys,N*N)
    a,b = divmod(v,N)
    out = np.zeros((len(keys),4))
    out[:,0] = abs(a-b)
    active = np.flatnonzero(a!=b)
    for pos in range(0,len(active),512):
        ids = active[pos:pos+512]
        u = np.clip((g[ids]/255-.04)/.9,0,1)
        gates = np.repeat(u*u*(3-2*u),P)
        for phase in PHASES:
            x,y = [evaluate(np.tile(UV,(len(ids),1)),np.repeat(code[ids]/255,P),
                            phase,gates,model,mode).reshape(len(ids),P,4) for code in (a,b)]
            def packed(z):
                return np.floor(z*np.array([127.5,127.5,127.5,255])+[128,128,128,.5])
            diff = abs(packed(x)-packed(y))
            chord = np.linalg.norm(x[:,:,:3]-y[:,:,:3],axis=-1).max(axis=1)
            now = np.column_stack((diff[:,:,3].max(axis=1),diff[:,:,:3].max(axis=(1,2)),
                                   np.degrees(2*np.arcsin(chord/2))))
            out[ids,1:] = np.maximum(out[ids,1:],now)
    assert not out[(g<=10)|(a==b),1:].any()
    return out


def groups(model):
    z,_,events = fixture(model)
    for name,v in (('cold',None),('one',1.),('half',1.5),('two',2.)):
        e = events['cold'] if v is None else weather(events['cold'],v)
        yield name,z,e


def main():
    model = load_model()
    for name,z,events in groups(model):
        records = [pairs(q,e) for q,e in zip(z,events)]
        keys = np.unique(np.concatenate([x for d in records for x in d.values()]))
        for mode in MODES:
            table = errors(keys,mode,model)
            for bits,original in records[0]:
                branches = [table[np.searchsorted(keys,d[bits,original])] for d in records]
                peaks = np.array([x.max(axis=0) for x in branches])
                highest = peaks.max(axis=0)
                subset = [x[x[:,0]==2] for x in branches if (x[:,0]==2).any()]
                print(name,mode,bits,int(original),*highest[:3].astype(int),f'{highest[3]:.10f}',
                      sum((peaks[:,1:3]>1).any(axis=1)),len(subset),sum((x[:,1:3]<=1).all() for x in subset),flush=True)


if __name__=='__main__':
    main()
