"""Check the constructed radiances, directions, control errors and saved table."""
from decimal import Decimal as D, localcontext
from pathlib import Path

from study import records


def expected(pair, key):
    elevated = key in ('E', 'EY')
    c = D(4)/5 if elevated else D(1)/3
    y = (1-c*c).sqrt() if key in ('Y', 'EY') else D(0)
    if pair == 'tilt':
        # n.L = (24c +/- 7y)/25. The squared half-vector term
        # is (24 + 24c +/- 7y)^2 / (25^2 * 2 * (1+c)).
        def tilt(offset):
            d = 24*c + offset
            return d*(24+d)**2 / (4 * 25**3 * (1+c))
        a, b = tilt(7*y), tilt(-7*y)
    else:
        a = c*(1+c)/4
        b = 3*c*(1+c)**2/16 if pair == 'width' else a
    signed = a-b
    if pair == 'tilt' and key in ('Y', 'EY'):
        assert signed > 0
    elif pair == 'width' and elevated:
        assert signed < 0
    else:
        assert abs(signed) < D('1e-45')
    d = abs(signed)
    return a, b, signed, d, 2*d, d/2, d


def check():
    wanted = {(p, k) for p in ('tilt', 'width', 'null') for k in ('X+', 'X-', 'E', 'Y', 'EY')}
    rows = Path(__file__).with_name('results.txt').read_text().splitlines()[1:]
    assert len(rows) == len(wanted)
    saved = {}
    for row in rows:
        p, k, *values = row.split()
        saved[p, k] = values
    assert set(saved) == wanted
    for p, k, values in records():
        wanted.remove((p, k))
        truth = expected(p, k)
        for source in (saved[p, k], values):
            assert len(source) == len(truth)
            for x, y in zip(source, truth):
                assert abs(D(str(x))-y) <= D('1e-12'), (p, k, x, y)
    assert not wanted
    print('PASS 15 paired conditions, 105 quantities checked against scalar formulas')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    with localcontext() as ctx:
        ctx.prec = 55
        check()
