"""Check the micrometre conversion and a constructed rounding boundary."""
from fractions import Fraction as F
from pathlib import Path
import sys
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from shelter.check import packed


def scale(article):
    records = [line.split() for line in (root/'penalties/weather.txt').read_text().splitlines()]
    def drift(method):
        row, = [r for r in records if r[:3] == ['modes',method,'ice']]
        return F(row[-1])*1000
    lower, higher = drift('main'), drift('both')
    # An 11-place mm value has at most 5e-9 micrometres of printed rounding.
    for value, shown in ((lower,'1.279'),(higher,'1.178'),(lower-higher,'0.101')):
        assert abs(value-F(shown))+F(1,10**8) < F(1,2000)
        assert shown+' µm' in article
    extended = (root/'PAPER.md').read_text()
    assert '0.101 µm of RMS drift' in extended and '0.00128 µm' in extended
    assert F('7.85') < 100*(lower-higher)/lower < F('7.95')
    header, = [r for r in records if r[:3] == ['errors','method','time']]
    for reference in ('ice_order','order_2s'):
        def error(method):
            row, = [r for r in records if r[:3] == ['errors',method,'average']]
            return F(row[header.index(reference)])*1000
        delta = error('both')-error('main')
        assert abs(delta-F('0.00128'))+F(1,10**8) < F('0.000005')


def construction(rime, shift_um, expected):
    # Thickness in mm. The two histories straddle symmetric points of smoothstep.
    span = F(8,5)
    centers = [span/3,2*span/3]
    half = shift_um/2000
    thickness = [x+delta for delta in (-half,half) for x in centers]

    def raw(x):
        t = x/span
        assert 0 < t < 1
        return 255*F(17,20)*rime*(3*t**2-2*t**3)

    def drift(z):
        return (z[2]-z[3])-(z[0]-z[1])

    signal = list(map(raw,thickness))
    assert drift(thickness) == drift(signal) == 0
    assert all(v % 1 != F(1,2) for v in signal)
    assert [int(v+F(1,2)) for v in signal] == expected
    # Cross-check the released floating-point packer, including the other bytes.
    states = np.array([[-float(x),float(rime)] for x in thickness])
    output = packed(states)
    assert np.array_equal(output[:2,:2],output[2:,:2])
    assert output[:,2].tolist() == expected
    return list(map(raw,centers)), drift(expected)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    article = (root/'article/ShortPaper.md').read_text()
    scale(article)
    for token in ('0.10 µm','18/289','3.5 and 10','3 to 4','36/289'):
        assert token in article
    for shift in (F(1,10),F(1,10000)):
        assert construction(F(18,289),shift,[3,10,4,10]) == ([F(7,2),10],1)
        assert construction(F(36,289),shift,[7,20,7,20]) == ([7,20],0)
    print('PASS original units, exact frost contrasts and floating-point bytes')
