"""Shift a set of map queries after calibration, keeping both fits fixed."""
from sheet import power, exponential, SITES, evaluate, compare
from test_sheet import test
from pathlib import Path
from decimal import Decimal as D

HERE = Path(__file__).resolve().parent
MODELS = (power, exponential)


def check(x):
    supported = 7 <= x <= 14 and all(7+f(7)[0] <= x <= 14+f(14)[0] for f in MODELS)
    try:
        readings = [evaluate(f,x) for f in MODELS]
    except ValueError:
        assert not supported
        return None
    assert supported
    for f in MODELS:
        for h in (.000025, .0000125):
            test(f,x,h)
    ref = abs(readings[0][4]-readings[1][4])
    return tuple(compare(abs(v[4]-v[6]),ref) for v in readings)


def main():
    source = (HERE/'sheet.txt').read_text().splitlines()[3:]
    previous = {(float(r[0]),r[1]):r[-1] for r in map(str.split, source)}
    print('cm offset_-0.3 nominal offset_+0.3 changed_power changed_exponential')
    for x in SITES:
        group = [check(float(D(str(x))+D(d)/10)) for d in (-3,0,3)]
        assert group[1] == tuple(previous[x,k] for k in ('power','exponential'))
        changed = [int(len({pair[i] for pair in group if pair}) > 1) for i in (0,1)]
        print(x, *['/'.join(pair) if pair else 'unsupported' for pair in group], *changed)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
