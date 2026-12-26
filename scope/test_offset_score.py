"""Only invented tables and ratios."""
from fractions import Fraction as F
from itertools import product
from offset_score import score, stats, PAIRS

for pair in PAIRS:
    assert score(tuple(map(F,range(256))),*pair) == (0,1)
    assert score((F(0),)*256,*pair) == (0,0)

# Opposite local slopes make the aligned and staggered ranges coincide.
table = [F(0)]*256
table[4:7] = [-1,0,1]
table[9:12] = [1,0,-1]
assert score(table,5,10) == (4,4)

for values in product((-1,1),repeat=6):
    table[4:7],table[9:12] = values[:3],values[3:]
    score(table,5,10)

assert stats([(0,0)])[0] == '1 | 0 | — | — | — | 0'
assert stats([(F(1,2),1),(F(1),1),(0,0)]) == (
    '1 | 2 | 0.500000 | 0.750000 | 1.000000 | 1',1,2)
assert stats([(F(1,2)+F(1,10**12),1)])[1] == 0
print('Affine, constant, opposite slopes, binary neighborhoods and decision checks passed.')
