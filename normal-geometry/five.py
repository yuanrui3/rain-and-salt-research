"""Integer-scaled panel of diffuse contrasts for FivePlan.md."""
from math import lcm
from fractions import Fraction as F
from itertools import product


def normals():
    points = []
    for i, j in product(range(-9, 10), repeat=2):
        r = i*i+j*j
        if r < 100:
            points.append((20*i, 20*j, 100-r, 100+r))
    scale = lcm(*(p[3] for p in points))
    values = [(x*(scale//d), y*(scale//d), z*(scale//d)) for x,y,z,d in points]
    assert len(set(values)) == len(points)
    assert all(x*x+y*y+z*z == scale**2 and z > 0 for x,y,z in values)
    return scale, values


def measure(n, high):
    x,y,z = n
    if high:
        return tuple(max(0, a+4*z) for a in (3*x,-3*x,3*y))
    return tuple(max(0, t) for t in (x,-x,y,-y,z))


def diff(a,b):
    return tuple(u-v for u,v in zip(a,b,strict=True))


def panel(points, scale, high=False, omit=None):
    # Count distinct measurement tuples associated with more than one chord.
    known = {}
    conflicts = set()
    wrong = worst = 0
    records = [(n, measure(n, high)) for n in points]
    for (a,u),(b,v) in product(records, repeat=2):
        chord = diff(a,b)
        s = diff(u,v)
        if omit is not None:
            s = s[:omit]+s[omit+1:]
        if known.setdefault(s, chord) != chord:
            conflicts.add(s)
        if omit is None:
            if high:
                p,q,r = s  # light responses multiplied by 5
                pred = (4*(p-q),4*(2*r-p-q),3*(p+q))
            else:
                p,q,r,t,w = s
                pred = (24*(p-q),24*(r-t),24*w)
            error = sum((x-24*y)**2 for x,y in zip(pred,chord,strict=True))
            wrong += error != 0
            worst = max(worst,error)
    label = ('high' if high else 'axes') if omit is None else 'omit'+str(omit)
    print(label, len(points)**2, len(known), len(conflicts),
          wrong if omit is None else '-', F(worst,(24*scale)**2) if omit is None else '-')
    return len(conflicts), wrong


def main():
    scale, points = normals()
    print('panel pairs distinct ambiguous linear_errors max_squared_error')
    assert panel(points, scale) == (0,0)
    for i in range(5):
        panel(points, scale, omit=i)
    assert panel([p for p in points if 5*p[2] > 3*scale], scale, True) == (0,0)
    panel(points, scale, True)


if __name__ == '__main__':
    assert __debug__
    main()
