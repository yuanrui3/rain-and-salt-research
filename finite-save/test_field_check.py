"""Invented unit normals, with different maximizing sites for each channel."""
from pathlib import Path
import sys
import numpy as np
from field_check import validate,peaks
sys.path.append(str(Path(__file__).resolve().parents[1]/'normal-geometry'))
from effective_trace import symbol

keys = [(0,0),(10,9),(15,3),(240,7),(255,7)]
def toy(pairs,path):
    assert pairs==keys
    n = np.zeros((5,16,3))
    n[:,:,2] = 1.
    r = np.full((5,16),.5)
    n[2,7] = [.6,0.,.8]
    n[3:,7] = [-.6,0.,.8]
    r[2,4] = .25
    r[3:,4] = .875
    return n,r


fields = validate(keys,symbol,toy)
assert peaks(fields,[])==(0.,0.)
assert peaks(fields,[((15,3),(240,7))])==(1.2,.625)
assert peaks(fields,[((0,0),(240,7))])[1]==.375
for defect in range(5):
    def altered(pairs,path):
        n,r = toy(pairs,path)
        if defect==0:
            n[0,0,2] = .9
        elif defect==1:
            r[0,3] = np.nan
        elif defect==2:
            r[4,0] += 2e-12
        elif defect==3 and path=='Second':
            n[2,7,0] *= -1
        elif defect==4:
            r[1,0] += 2e-12
        return n,r
    try:
        validate(keys,symbol,altered)
    except AssertionError:
        continue
    raise AssertionError('Corrupt field accepted')
fields[1][(15,3)][1][4] += 1e-5
try:
    peaks(fields,[((15,3),(240,7))])
except AssertionError:
    pass
else:
    raise AssertionError('Divergent peaks accepted')
print('PASS separate maximizing sites and six field corruptions')
