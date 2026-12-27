"""Exact discrete reconstruction from registered synthetic roughness tables."""
import numpy as np
from wash_alias import reference,replay,material,neural,TOL
from wash_probe import closure,site,recover


def fields(mode):
    points = reference.POINTS
    f = np.arange(17)/16
    p = [pt for pt in points for _ in f]
    z = np.tile(f,len(points))
    y = material(mode,p,z)[:,3]
    if mode=='neural':
        other = neural(p,z,replay.NET)[:,3]
    elif mode=='reference':
        other = np.array([reference.surface(x,y,t)[3] for (x,y),t in zip(p,z,strict=True)])
    else:
        other = .09+.42*z
    np.testing.assert_allclose(y,other,atol=TOL,rtol=0)
    return y.reshape(-1,17),other.reshape(-1,17)


def rounded(y,b):
    maximum = (1<<b)-1
    fast = np.floor(y*maximum+.5).astype(int)
    def exact(x):
        p,q = float(x).as_integer_ratio()
        return (2*p*maximum+q)//(2*q)
    check = np.array([exact(v) for v in y.flat]).reshape(y.shape)
    return fast,int(np.count_nonzero(fast!=check))


def inspect(y,tol):
    a,b = np.triu_indices(17,1)
    gaps = abs(y[:,a]-y[:,b])
    equal = gaps<=tol
    bad = np.argwhere(equal)
    first = '-'
    if len(bad):
        i,j = bad[0]
        first = f'{i}/{a[j]}/{b[j]}'
    inc = np.diff(y,axis=1)
    return (int(np.sum((inc>tol).all(axis=1))),int(np.sum(~equal.any(axis=1))),
            len(bad),first,inc.min(),gaps.min(),int(gaps.min(axis=1).argmin()))


def main():
    functions = sorted(closure(16,(2,3)))
    print('mode bits increasing injective pairs first_site/levels min_step min_gap path_differences primary_rounding alternate_rounding')
    for mode in ('neural','reference','base'):
        y,z = fields(mode)
        assert y.shape==(221,17)
        *counts,step,gap,worst = inspect(y,TOL)
        print(mode,'raw',*counts,f'{step:.12f}',f'{gap:.12f}','- - -')
        best = None
        for b in range(4,13):
            codes,err = rounded(y,b)
            other,err2 = rounded(z,b)
            info = inspect(codes,0)
            print(mode,b,*info[:-1],np.count_nonzero(codes!=other),err,err2)
            if best is None and info[1]==221:
                best = b,codes
        if best is None:
            print('no width',mode)
            continue
        bits,data = best
        for row in data:
            lookup = {v:i for i,v in enumerate(row)}
            assert [lookup[v] for v in row]==list(range(17))
        row = data[worst]
        lookup = {v:i for i,v in enumerate(row)}
        for response in functions:
            assert recover(16,lambda x:lookup[row[response[x]]])==site(response)
        print('pass',mode,bits,worst,len(functions))


if __name__=='__main__':
    main()
