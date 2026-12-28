"""Independent levels built from raw normals or decoded base texels."""
from drift_order_filter import HERE,sha256,np,blocks,unit,variants,predictions,drift,direction,decode,encode

PLAN = 'a4e6c0a4899ccf6e4d4f11df6274ec815906aac3909da091a1ecdb147c75daf5'


def store(x,g,b):
    if g=='power':
        return decode(x,b)
    y,bad = encode(x,8,b,*np.unique(x[...,:2],return_inverse=True))
    if bad:
        raise ValueError('invalid level')
    return y


def row(k,h,g,b,p,x,t,y):
    a,d = drift(t),drift(y)
    z,w = a<=1e-12,d<=1e-12
    return [str(v) for v in (k,h,g,b,p,direction(drift(x)),direction(a),direction(d),
                             (w & ~z).sum(),(z & ~w).sum(),
                             f'{np.linalg.norm(y-t,axis=-1).max():.12e}',f'{abs(d-a).max():.12e}')]


def main():
    assert __debug__ and sha256((HERE/'DriftOrderLevelPlan.md').read_bytes()).hexdigest()==PLAN
    lines = (HERE/'drift-order-filter.txt').read_text().splitlines()
    print(lines[0])
    controls = iter(lines[1:])
    for k,x,f in predictions():
        for h,g,b,p,y in variants(x):
            t = unit(blocks(x,h))
            expected = next(controls).split()
            actual = row(k,h,g,b,p,x,t,y)
            assert actual[:10]==expected[:10]
            np.testing.assert_allclose(list(map(float,actual[10:])),list(map(float,expected[10:])),
                                       rtol=0,atol=3e-15)
            if p=='sites':
                for name,source in [('direct',t),('rebuilt',y)]:
                    print(*row(k,h,g,b,name,x,t,store(source,g,b)))
    assert not list(controls)


if __name__=='__main__':
    main()
