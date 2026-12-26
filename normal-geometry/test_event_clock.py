from fractions import Fraction as Q
from math import ceil
from event_clock import boundaries,encode,decode

for limit in (0,1,19,20,Q(81,4)):
    for delays in ((0,), (1,11), (0,1,2,3), (Q(1,3),Q(2,3),Q(5,3),Q(31,3))):
        cuts = boundaries(limit,delays,10)
        def ticks(t):
            return tuple(ceil(Q(t+d,10)) for d in delays)
        words = {}
        for i in range(int(limit*12)+1):
            t = Q(i,12)
            j = encode(t,cuts)
            assert ticks(decode(j,cuts,limit))==ticks(t)
            assert words.setdefault(ticks(t),j)==j
            if t>=10:
                assert encode(t-10,cuts)==j-len({d%10 for d in delays})
        assert len(words)==len(cuts)+1
print('Exact event classes, ties, periodic translation and duplicate phases passed')
