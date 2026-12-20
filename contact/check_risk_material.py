"""Check the common-depth derivative and endpoint separation independently."""
from math import cos, fsum, sqrt, tanh, tau
from pathlib import Path

import reference as ref


def check():
    squares = []
    counts = [0, 0]
    for x,y in ref.POINTS:
        z0 = ref.thickness(x,y,8,False)
        d = ref.thickness(x,y,8,True) - z0

        def response(z):
            return ref.surface(x,y,z+d)[3] - ref.surface(x,y,z)[3]

        def depth(t):
            return z0 if y < 0 else z0 - (8*t if x <= 0 else 9*(1-t))/256

        left, right = response(depth(0)), response(depth(1))
        squares.append((right-left)**2)
        if y < 0 or d == 0:
            assert left == right
            continue
        counts[int(x > 0)] += 1
        assert right < left if x <= 0 else right > left
        height = fsum(weight*cos(tau*(a*(2*x+17)/34 + b*(2*y+13)/26) + phase)
                      for (a,b,weight), phase in zip(ref.WAVES,ref.PHASE,strict=True))
        k = 3.2*height - .9
        for j in range(33):
            z = depth(j/32)
            assert 0 < z <= .25 and 0 < d <= .5
            a, b = tanh(k+1.8*z), tanh(k+1.8*(z+d))
            derivative = .1088*((b-a)*(1-1.8*z*(a+b))+1.8*d*(1-b*b))
            step = 2**-17
            central = (response(z+step)-response(z-step))/(2*step)
            assert min(derivative,central) > 0 and abs(derivative-central) < 1e-9
            assert min(left,right) <= response(z) <= max(left,right)
    assert counts == [24,19] and len(squares) == 221
    distance = sqrt(fsum(squares)/221)
    rows = Path(__file__).with_name('common_loss.txt').read_text().splitlines()
    row, = [line.split() for line in rows if line.startswith('gap analytic rough ')]
    assert abs(distance-float(row[3])) < 1e-12
    assert abs(distance/2-float(row[4])) < 1e-12
    print('PASS 1419 derivative checks across 43 changing sites and all 221 endpoints')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
