"""Direct box filters on registered weather normals and signed coordinates."""
from drift_order_power import HERE,sha256,np,predictions,quantize,decode,encode,drift,reconstruct
from drift_order_fixed import code

PLAN = '84e804fdcd030aebb5afc1d2126b42f05e69ccf6de59e4b412bd1669537ca2d1'
GRIDS = ('linear','power')


def blocks(x,size):
    n = 4//size
    return x.reshape(*x.shape[:-2],n,size,n,size,x.shape[-1]).mean(
        axis=(-2,-4)).reshape(*x.shape[:-2],n*n,x.shape[-1])


def unit(x):
    length = np.linalg.norm(x,axis=-1,keepdims=True)
    if not np.isfinite(length).all() or length.min()<=0:
        raise ValueError('invalid block')
    return x/length


def lift(uv,grid,wide):
    pair = uv/8 if grid=='linear' else uv*abs(uv)/8
    if not np.isfinite(pair).all() or abs(uv).max()>1:
        raise ValueError('unsupported coordinate')
    z = 1-(pair*pair).sum(axis=-1,keepdims=True)
    if z.min()<=0:
        raise ValueError('invalid lift')
    y = np.concatenate([pair,np.sqrt(z)],axis=-1)
    if wide:
        return y
    y[...,:2] = pair.astype(np.float32)
    return next(reconstruct(y))[1]


def variants(x):
    if not np.isfinite(x).all() or x[...,2].min()<=0 or abs(x[...,:2]).max()>.125:
        raise ValueError('invalid input')
    v,idx = np.unique(x[...,:2],return_inverse=True)
    a = x[...,:2]*8
    for grid in GRIDS:
        raw = a if grid=='linear' else np.sign(a)*np.sqrt(abs(a))
        for h in (2,4):
            yield h,grid,0,'ideal',lift(blocks(raw,h),grid,True)
        for b in (12,16):
            m = 2**(b-1)-1
            table = np.array([code(float(t),8,b) if grid=='linear' else
                              quantize(float(t),m) for t in v],dtype=np.float64)
            q = table[idx.ravel()].reshape(a.shape)
            if grid=='linear':
                sites,bad = encode(x,8,b,v,idx)
                assert not bad
            else:
                sites = decode(x,b)
            assert np.array_equal(sites,lift(q/m,grid,False))
            for h in (2,4):
                yield h,grid,b,'sites',unit(blocks(sites,h))
                yield h,grid,b,'codes',lift(blocks(q,h)/m,grid,False)


def direction(v):
    a,b = np.sqrt(np.mean(v*v,axis=1))
    return 'L' if b-a < -1e-9 else 'H' if b-a > 1e-9 else 'T'


def main():
    assert __debug__ and sha256((HERE/'DriftOrderFilterPlan.md').read_bytes()).hexdigest()==PLAN
    print('assignment size grid bits path original target output lost new vector rms')
    for k,x,f in predictions():
        orig = direction(drift(x))
        ref = {h:unit(blocks(x,h)) for h in [2,4]}
        for h,g,b,p,y in variants(x):
            t = ref[h]
            a,d = drift(t),drift(y)
            z,w = a<=1e-12,d<=1e-12
            print(k,h,g,b,p,orig,direction(a),direction(d),(w & ~z).sum(),(z & ~w).sum(),
                  f'{np.linalg.norm(y-t,axis=-1).max():.12e}',f'{abs(d-a).max():.12e}')


if __name__=='__main__':
    main()
