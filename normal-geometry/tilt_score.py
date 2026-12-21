"""Check the maximum on each sampled grid against independent lamp integrals."""
from decimal import localcontext
from functools import lru_cache
from math import fsum
from pathlib import Path
from hemisphere import moment
from horizon_check import AXES, PREC, direction, kernel, projection
from tilt import Gap, collect, search, GUARD, THRESHOLD


def polygon_gap(pairs, axis):
    # Accumulate within each signed footprint, without combining coefficients
    # across sites. Repeated polygon evaluations on identical inputs are cached.
    h = tuple(map(float, axis))
    @lru_cache(maxsize=65536)
    def product(a,b):
        try:
            return moment(a,b,h)
        except ValueError:
            with localcontext() as ctx:
                ctx.prec = PREC
                return float(kernel(direction(PREC,a), direction(PREC,b),
                                    direction(PREC,h), projection))
    def energy(field):
        raw, w = field
        n = [tuple(map(float,v)) for v in raw]
        return fsum((1 if i == j else 2)*w[i]*w[j]*product(n[i],n[j])
                    for i in range(len(n)) for j in range(i+1))
    value = fsum(energy(x)-energy(y) for x,y in pairs)/len(pairs)
    product.cache_clear()
    return value


def run(pairs, archived):
    gap = Gap(*collect(pairs))
    labels = ('+x','-x','+y','-y','+z')
    for key, score in zip(labels,gap(AXES[:5]),strict=True):
        if not abs(archived[key]-score) <= GUARD:
            raise ArithmeticError('old axial score not recovered')
    checks = {}
    for level, count, peak, axis, bound, tag in search(gap):
        key = tuple(map(float,axis))
        if key not in checks:
            checks[key] = polygon_gap(pairs,axis)
        audit = checks[key]
        if not abs(peak-audit) <= GUARD or (audit-GUARD > THRESHOLD) != (tag=='witness'):
            raise ArithmeticError('polygon verification failed')
        if not bound >= peak + GUARD or not axis[2] >= 0:
            raise ArithmeticError('invalid axis or enclosure')
        yield (level,count,gap.size,peak,*key,audit,bound,tag)


def main():
    from horizon_score import load_streams, filters, field
    ref, area, original = load_streams()
    archive = Path(__file__).with_name('horizon.txt').read_text().splitlines()
    results = []
    for width in (5,0):
        axial = {p[2]:float(p[5]) for p in map(str.split, archive)
                 if p[:2]==['axis',str(width)]}
        assert len(axial)==6
        pairs = [(field(ref,area,s),field(ref,original,s)) for s in filters(width)]
        assert len(pairs) == 165
        for row in run(pairs,axial):
            n,count,*values,tag = row
            results.append((width,n,count,*(format(x,'.14e') for x in values),tag))
    print('width intervals samples B largest x y z polygon upper verdict')
    for r in results:
        print(*r)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    main()
