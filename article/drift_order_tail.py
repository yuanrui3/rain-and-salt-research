"""Independent component exponential bound for the half-output comparison."""
from decimal import Decimal as D, localcontext, ROUND_CEILING
from fractions import Fraction as F
from hashlib import sha256
from drift_order_half import tables, moments, model, get_fields, HERE, dot, SCALE
from drift_order_unit import solve

PLAN = 'a2f3ff46fad7920e4eee3d09544155554caafb13aba0fa4837e6037be5006910'
GRID = range(-34,-19)


def components(g):
    todo = set().union(*(set(ij) for ij in g))
    while todo:
        active = {min(todo)}
        previous = set()
        while previous!=active:
            previous = active.copy()
            for i,j in g:
                if i in active or j in active:
                    active.update([i,j])
        todo -= active
        yield {ij:v for ij,v in g.items() if ij[0] in active}


def groups(values,g):
    opts,p,*_ = tables(values)
    for sub in components(g):
        keys = sorted(set().union(*(set(ij) for ij in sub)))
        reduced = {(keys.index(i),keys.index(j)):v for (i,j),v in sub.items()}
        xs,ps = [opts[i] for i in keys],[p[i] for i in keys]
        m,v,_ = moments(reduced,xs,ps)
        low,y,w = solve(xs,reduced,min)
        assert w<=4 and low==sum(t*dot(y[i],y[j]) for (i,j),t in reduced.items())
        assert m>=low and v>=0 and (m==low)==(v==0)
        yield m,v,low


def upper(parts,k):
    with localcontext() as ctx:
        ctx.prec = 64
        ctx.rounding = ROUND_CEILING
        def up(q):
            return D(q.numerator)/D(q.denominator)
        t = F(2)**k
        # Decimal exp is nearest-even. Its next representable successor
        # bounds it from above even if that operation rounded down.
        value = up(-t*sum(m for m,v,lo in parts)).exp().next_plus()
        for m,v,lo in parts:
            if v:
                b = m-lo
                x = t*b
                excess = up(x).exp().next_plus()-D(1)+up(-x)
                assert excess>=0
                value *= 1+up(v/b**2)*excess
        return min(D(1),value)


def main():
    assert __debug__ and sha256((HERE/'DriftOrderTailPlan.md').read_bytes()).hexdigest()==PLAN
    fields,_,arms = get_fields(True)
    table,rows,g = model(fields,arms)
    parts = [part for j in range(16)
             for part in groups([tuple(map(float,t[j,:3])) for t in table],g)]
    m,v,low = map(sum,zip(*parts,strict=True))
    baseline = (HERE/'drift-order-arithmetic.txt').read_text().splitlines()
    assert F(low,164*16*SCALE**2)==F(int(baseline[4].split()[1]),int(baseline[0].split()[1]))
    print('groups',len(parts),'constant',sum(v==0 for _,v,_ in parts))
    risks = {k:upper(parts,k) for k in GRID}
    with localcontext() as ctx:
        ctx.rounding = ROUND_CEILING
        for k,x in risks.items():
            print(k,f'{x:.12e}')
        best = min(risks,key=risks.get)
        print('best',best,f'{risks[best]:.12e}','cantelli',f'{float(v/(v+m*m)):.10e}')


if __name__=='__main__':
    main()
