"""Check the separate weather-clock identity on synthetic multiplicative factors."""
from fractions import Fraction as F
from itertools import product

COEFFS = ((1,0),(0,1),(2,1),(1,2),(0,0))
FORCING = ((0,0),(2,0),(0,1),(1,2))


def remember(weather):
    x = y = 0
    prefix = []
    for a,b in weather:
        x += a
        y += b
        prefix.append((x,y))
    return prefix


def compare(weather,wet):
    clock = remember(weather)
    latest = max((i for i,w in enumerate(wet) if w),default=None)
    for a,b in COEFFS:
        replay = F(0)
        for (x,y),reset in zip(weather,wet,strict=True):
            if reset:
                replay = F(1)
            else:
                replay *= F(1,2)**(a*x)*F(1,2)**(b*y)
        restored = F(0)
        if latest is not None:
            u,v = clock[latest]
            final_x,final_y = clock[-1]
            restored = F(2)**(a*(u-final_x)+b*(v-final_y))
        assert replay==restored


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    count = 0
    for weather in product(FORCING,repeat=4):
        for wet in product((False,True),repeat=4):
            compare(weather,wet)
            count += len(COEFFS)
    # Same total forcing and last wet tick. Move the drying pulse across the reset.
    first,second = ((2,0),(0,0)),((0,0),(2,0))
    assert remember(first)[-1]==remember(second)[-1]
    assert remember(first)[0]!=remember(second)[0]
    def after_reset(series):
        return F(1,2)**series[1][0]
    assert (after_reset(first),after_reset(second))==(1,F(1,4))
    print(count,'exact clock comparisons and reset-order control passed')
