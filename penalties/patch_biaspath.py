"""Signed modelling, implementation and material residuals."""
from patch_limit import D,V,WIDTHS,profile,product,smooth,nearest,np
from patch_shade import evaluate,load_model,UV,PHASES


def tables(mode,model):
    z = np.stack([evaluate(np.tile(UV,(55,1)),np.repeat(np.arange(55)/255,16),
                           phase,1.,model,mode).reshape(55,16,4) for phase in PHASES],axis=1)
    y = np.floor(z*[127.5,127.5,127.5,255]+[128,128,128,.5]).astype(np.int64)
    return y[:,:,:,3].reshape(55,-1),y[:,:,:,:3].reshape(55,-1)


def rows(w):
    amp = profile(V)
    hard = nearest(amp*(D>0)).ravel()
    intended = nearest(amp*smooth(D/w)).ravel()
    for name,x in [('intended',intended),('product',nearest(product(w,60)).ravel()),
                   ('limit',nearest(amp*(D>=w)).ravel())]:
        yield name,hard,intended,x


def stats(ref,model,h,t,x):
    a = ref[t]-ref[h]
    b = ref[x]-ref[t]
    c = model[x]-ref[x]
    total = model[x]-ref[h]
    np.testing.assert_array_equal(a+b+c,total)
    sums = [int((y*y).sum()) for y in (a,b,c,total)]
    cross = [int(2*(i*j).sum()) for i,j in ((a,b),(a,c),(b,c))]
    assert sums[3]==sum(sums[:3])+sum(cross)
    def delta(target):
        return ((model[x]-ref[target])**2-(model[t]-ref[target])**2).sum(axis=1)
    diff = delta(h)
    counts = [(diff<0).sum(),(diff==0).sum(),(diff>0).sum(),(x!=t).sum(),
              ((diff<0)&(delta(t)>0)).sum()]
    return [*(f'{np.sqrt(y/a.size):.9f}' for y in sums),
            *(f'{y/a.size:.9f}' for y in cross),*counts]


if __name__=='__main__':
    model = load_model()
    analytic,neural = [tables(mode,model) for mode in ('reference','neural')]
    for w in WIDTHS:
        for label,h,t,x in rows(w):
            for j,group in enumerate(('rough','normal')):
                print(w,label,group,*stats(analytic[j],neural[j],h,t,x))
