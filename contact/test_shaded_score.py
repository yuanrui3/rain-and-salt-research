"""Constructed rounding and decision tests without any calibrated table."""
from math import inf, nan, nextafter
from shaded_score import quantize, measure, summarize

for bits in (8,12):
    half = 1<<(bits-1)
    assert quantize(0,bits) == (0,False)
    assert quantize(1,bits) == (2*half-1,False)
    assert quantize(.5,bits) == (half,True)
    assert quantize(nextafter(.5,0),bits) == (half-1,True)
    assert quantize(.5+2e-12,bits) == (half,False)
    assert measure([.5]*256,bits) == (1,256)
    for invalid in (-1,2,inf,nan):
        try:
            quantize(invalid,bits)
        except ValueError:
            continue
        raise AssertionError(invalid)
assert measure([k/255 for k in range(256)],8) == (32641,0)
assert summarize([(32768,0),(32769,1)]*8) == (
    '32768 | 32768.5 | 32769 | 15 bits × 8, 16 bits × 8 | 8 | 8',8)
assert summarize([(1,0)]*7+[(5559681,1)]*9)[1] == 9
print('Rounding, ties, margins, identity, median and bit thresholds passed.')
