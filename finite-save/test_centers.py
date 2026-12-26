from fractions import Fraction as Q
import numpy as np
from layout import point
from verify_centers import verify

intervals = [point(Q(1,5)),point(Q(2,5)),(Q(71,100),Q(73,100))]
events = [(0,0,[(0,0,1)]),(0,0,[(0,0,0),(0,1,4)]),(0,0,[(1,1,1)])]
initial = [(2,5),(3,2)]


def direct(xs):
    assert len(xs)<=128
    return np.array([[[2-int(x>Q(1,5))-int(x>Q(2,5)),5-int(x>Q(2,5))],
                      [3,2-int(x>Q(72,100))]] for x in xs])


centers = [point(x) for x in [1,Q(2,5),0,Q(71,500),Q(9,20)]]*63
centers.extend([(Q(3,4),Q(4,5)),(Q(1,4),Q(2,5))])
assert verify(initial,events,intervals,centers,direct)==[3,1,0,0,2]*63+[3,1]
for h in [(Q(2,5),Q(41,100)),(Q(72,100),Q(73,100))]:
    try:
        verify(initial,events,intervals,[h],direct)
    except ArithmeticError:
        continue
    raise AssertionError('Accepted uncertified representative')
try:
    verify(initial,events,intervals,centers,lambda xs:direct(xs)+1)
except AssertionError:
    pass
else:
    raise AssertionError('Accepted corrupted raw byte')
print('PASS 317 shuffled centers, duplicate and half-up ties, corrupted solver')
