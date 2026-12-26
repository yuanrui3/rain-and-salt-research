from fractions import Fraction as Q
import numpy as np
from replay_audit import precise,direct,audit

heats = [Q(0),Q(1,20),Q(7,13),Q(1)]
words = direct(heats)
for i,h in enumerate(heats):
    for k in (0,20,128,300,500,715,720):
        j,f = precise(h,k)
        assert j*256+f==words[i,k]
assert words[0,0]==0 and words[0,720]>0
mapping = np.arange(65536)
empty = [(0,0,set(),{})]*len(heats)
assert audit(heats,heats,empty,mapping)
try:
    audit(heats,heats[::-1],empty,mapping)
except AssertionError:
    pass
else:
    raise AssertionError('Reversed midpoint assignment accepted')
print('Scalar and vector packing agree on invented heats. Reversed centers rejected.')
