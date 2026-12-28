"""Conditional audit of the known two-by-two power-grid decisions."""
from decimal import Decimal as D, localcontext
from drift_order_level import HERE,sha256,np,unit,store,blocks,predictions,drift
from drift_order_filter import lift

PLAN = 'dbfa2cdccb3875c8627516d14b43a278f13b0aa41b6e163b6e095bf6205ff722'


def gap(x):
    # Convert all binary64 values to integers with a common denominator.
    n,e = np.frexp(x)
    assert np.min(e)>=-100
    u = np.ldexp(n,53).astype(np.int64).astype(object) << (e+100).astype(object)
    v = (u[:,:,2]-u[:,:,0])-(u[:,:,3]-u[:,:,1])
    with localcontext() as ctx:
        ctx.prec = 70
        a,b = [(D(sum(row.ravel()))/(164*4*2**306)).sqrt() for row in v*v]
        g = b-a
        approx = np.sqrt((drift(x)**2).mean(axis=1))
        assert abs(float(g)-(approx[1]-approx[0]))<1e-16
        return g


def sign(v):
    return 'H' if v>D('1e-9') else 'L' if v<D('-1e-9') else 'T'


def main():
    assert __debug__ and sha256((HERE/'DriftOrderFilterMarginPlan.md').read_bytes()).hexdigest()==PLAN
    archive = {}
    for file in ['filter','level']:
        for line in (HERE/f'drift-order-{file}.txt').read_text().splitlines()[1:]:
            k,h,g,b,p,orig,t,o,*rest = line.split()
            if h=='2' and g=='power' and b in ('0','16'):
                archive[int(k),p] = (t,o)
    assert len(archive)==165
    print('assignment target ideal sites codes direct rebuilt')
    for k,x,_ in predictions():
        target = unit(blocks(x,2))
        base = store(x,'power',16)
        sites = unit(blocks(base,2))
        q = np.sign(base[...,:2])*np.rint(np.sqrt(8*abs(base[...,:2]))*32767)
        assert np.array_equal(lift(q/32767,'power',False),base)
        codes = lift(blocks(q,2)/32767,'power',False)
        uv = np.sign(x[...,:2])*np.sqrt(8*abs(x[...,:2]))
        ideal = lift(blocks(uv,2),'power',True)
        scores = [gap(target)]
        for p,y in [('ideal',ideal),('sites',sites),('codes',codes),
                    ('direct',store(target,'power',16)),('rebuilt',store(sites,'power',16))]:
            scores.append(gap(y))
            assert (sign(scores[0]),sign(scores[-1]))==archive[k,p]
        print(k,*(f'{g:.14e}' for g in scores))


if __name__=='__main__':
    main()
