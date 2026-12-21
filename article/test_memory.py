"""Trace the storage claims in the article and appendix to their distinct experiments."""
from decimal import Decimal as D, ROUND_CEILING
from math import asin, atan, cos, exp, floor, pi, sin, tan
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    return [s.split() for s in (ROOT/name).read_text().splitlines()]


def upper(x):
    return str(x.quantize(D('.000001'), rounding=ROUND_CEILING))


def packed(x, f):
    def curve(a):
        t = min(a, 1.)
        return t*t*(3-2*t)
    return tuple(floor(.5+255*y) for y in (curve(x/1.25), x/10, .85*f*curve(x/1.6)))


def verify(main, appendix):
    data = rows('frost-code/results.txt')
    for j, expected in enumerate((218, 73, 32)):
        for prefix in ('minimum', 'equal'):
            bins = [r for r in data if r[0] == prefix+str(j)]
            assert len(bins) == 2
            assert all(int(r[1]) == expected and r[-1][j] == 'Y' for r in bins)
    assert '218, 73 and 32 bins at endpoint tolerances of 1/510, 1/255 and 2/255' in appendix
    assert 'half that tolerance required all 218 frost indices' in main

    pairs = rows('frost-code/signed.txt')
    bounds = [list(map(D, r[1:])) for r in pairs if r[0] in ('original', 'independent')]
    assert len(bounds) == 4
    lower, rough, normal = zip(*bounds)
    assert min(lower) > D(1)/255 > max(max(rough), max(normal))
    count = len(range(0, 218, 2))
    assert count == 109 and (count-1).bit_length() == 7
    assert f'exactly {count} labels' in main
    assert 'one byte per eight frost readings' in main
    assert f'roughness error by {upper(max(rough))}' in appendix
    assert f'normal error by {upper(max(normal))}' in appendix
    assert 'fixed' in main and 'common' in appendix

    start = (1.61, 1.62)
    end = [x-56/85 for x in start]
    assert '1.61 and 1.62 mm' in main and 'all three bytes differed' in main
    assert packed(start[0], .8) == packed(start[1], .8)
    future = [packed(x, .8*exp(-.315)) for x in end]
    assert all(x != y for x, y in zip(*future))
    assert str(packed(start[0], .8)) in appendix
    assert f'{future[0]} and {future[1]}' in appendix
    assert '56/85 mm' in appendix

    beta, delta = pi/18, pi/180
    t2 = tan(beta/2)**2
    cap = (ROOT/'normal-geometry/Cap.md').read_text()
    last, = [s.split('|')[2].strip() for s in cap.splitlines() if s.startswith('| 160 |')]
    hi = float(last)
    assert f'bounded the twist by {upper(D(last))} radians' in appendix
    # Fifty rim steps after the radial legs give an attainable angle.
    lo = 100*atan(sin(delta)*(cos(delta)**2-cos(beta)**2)**.5/(cos(delta)**2+cos(beta)))
    assert 0 < lo < hi
    spans = [pi, 40*atan(t2), 116*asin(t2), hi]
    table = [line for line in appendix.splitlines() if line.startswith('* **')]
    assert len(table) == 4
    for j, (line, span) in enumerate(zip(table, spans)):
        bits = int(line.split('**')[1].split()[0])
        assert 2*sin(span/2**(bits+1)) < .01
        assert 2*sin((lo if j == 3 else span)/2**bits) >= .01
    assert 'do not apply to the fixed pond material' in appendix


def run():
    paper = (ROOT/'PAPER.md').read_text()
    main = paper.split('#### How much of the material input can we discard?')[1].split('#### ')[0]
    appendix = (ROOT/'Appendices.md').read_text().split('### What a stored reading can replace')[1].split('### Tracing the change back to frost')[0]
    verify(main, appendix)
    changes = [('109 labels', '108 labels'), ('1.62 mm', '1.63 mm'),
               ('0.002423', '0.002422'), ('220, 25, 82', '220, 25, 81'),
               ('0.159304', '0.159303'), ('**4 bits**', '**3 bits**')]
    for old, new in changes:
        try:
            verify(main.replace(old, new), appendix.replace(old, new))
        except AssertionError:
            continue
        raise AssertionError(old)
    print('PASS frost endpoints, signed bounds, collision, four orientation budgets and six mutations')


if __name__ == '__main__':
    run()
