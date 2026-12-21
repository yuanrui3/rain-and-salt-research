"""Reconstruct printed comparisons from decimal constants and implicit coordinates."""
from decimal import Decimal as D, localcontext
from pathlib import Path

HERE = Path(__file__).resolve().parent


def angle(m):
    # All slopes of the reconstructed sheet in this calculation are below 0.1.
    assert 0 <= m < D('.1')
    radians = sum((-1)**j*m**(2*j+1)/(2*j+1) for j in range(32))
    return radians*180/D('3.14159265358979323846264338327950288419716939937510582097494')


def solve(x, family):
    def field(y):
        if family == 'power':
            u = D('.66')*(D('5.5')/y)**D('4.04')
            h = D('.26')*(D('5.5')/y)**D('3.25')
            return u,h,D('4.04')*u/y,D('3.25')*h/y
        u = D('.54')*((D('5.5')-y)/D('2.035')).exp()
        h = D('.25')*((D('5.5')-y)/D('2.31')).exp()
        return u,h,u/D('2.035'),h/D('2.31')
    if not 7+field(D(7))[0] <= x <= 14+field(D(14))[0]:
        return None
    r = x
    for _ in range(10):
        u,h,c,m = field(r)
        r -= (r+u-x)/(1-c)
    u,h,c,m = field(r)
    assert abs(r+u-x) < D('1e-48')
    jac = 1-c
    s,a,b = angle(m/jac),angle(m),angle(field(x)[3])
    return r,u,jac,h-field(x)[1],s,a,b,(s-a)/(s-b),s-b


def main():
    archive = (HERE/'sheet.txt').read_text().splitlines()[3:]
    printed = {tuple(line.split()[:2]):line.split()[2:] for line in archive}
    count, checks = 0,0
    for line in (HERE/'offsets.txt').read_text().splitlines()[1:]:
        site, *decisions = line.split()
        for k in range(3):
            x = D(site)+D('.3')*(k-1)
            families = ('power','exponential')
            pair = [solve(x,name) for name in families]
            if None in pair:
                assert decisions[k] == 'unsupported'
                continue
            gap = abs(pair[0][4]-pair[1][4])
            ranks = []
            for name, row in zip(families, pair, strict=True):
                assert abs(row[-1]-gap) > D('1e-9')
                ranks.append('transport' if row[-1] > gap else 'fit')
                if k == 1:
                    values = printed[site,name]
                    for predicted, actual in zip((*row,gap),values[:-1],strict=True):
                        assert abs(predicted-D(actual)) <= D('5e-10')
                        checks += 1
                count += 1
            assert '/'.join(ranks) == decisions[k]
    assert (count,checks) == (46,160)
    print('PASS decimal Newton inversions, 46 comparisons and 160 printed quantities')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    with localcontext() as c:
        c.prec = 55
        main()
