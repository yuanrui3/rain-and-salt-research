"""Independently recover every summary by direct vector subtraction."""
from itertools import combinations
from math import fsum,dist,hypot
from pathlib import Path
from action_bounds import constant_target,normals,published,D

HERE = Path(__file__).resolve().parent


def audit(E,I,A):
    xyz = normals(E,I,A)
    assert len(xyz)==4 and all(abs(hypot(*x)-1)<=2e-14 for x in xyz)
    e = [(x,y,z-1) for x,y,z in xyz]
    signs = (-1,1,1,-1)
    endpoint = fsum(dist(x,(0,0,1))**2 for x in xyz)/4
    d = [tuple(v-u for u,v in zip(xyz[i],xyz[i+1])) for i in (0,2)]
    action = fsum(hypot(*x)**2 for x in d)/2
    interaction = dist(*d)**2
    cross = 2*fsum(signs[i]*signs[j]*sum(x*y for x,y in zip(e[i],e[j]))
                   for i,j in combinations(range(4),2))
    return endpoint,interaction,cross,action


n = 0
for j in range(33):
    E = j/8
    for k in range(17):
        I = E*(4-E)*k/4
        low,high = constant_target(E,I)
        for A in (low,(low+high)/2,high):
            assert dist(audit(E,I,A),(E,I,I-4*E,A))<5e-14
            n += 1
for args in [(5,0,0),(0,1,0),(1,1,0),(1,0,3.1),(4,1,1)]:
    try:
        normals(*args)
    except ValueError:
        continue
    raise AssertionError('Invalid construction accepted')
print('PASS',n,'common-target endpoint, response, interaction and cross-term reconstructions')

text = (HERE.parent/'texture/replay.txt').read_text()
scores,lo,hi = published(text)
assert D('0.9421434e-6')<lo<D('0.9421435e-6')
assert D('6.9986346e-6')<hi<D('6.9986347e-6')
assert lo==scores['10','72816','full'][1]/4
assert hi==constant_target(*scores['10','72814','full'][:2])[1]
assert lo<D('2e-6')<D('4e-6')<hi
count = 0
for small in ('full','offset'):
    for (step,tile,method),(E,I,C) in scores.items():
        if tile=='mean':
            continue
        A = 2e-6 if method==small else 4e-6
        out = audit(float(E),float(I),A)
        assert max(abs(x-y) for x,y in zip(out,(float(E),float(I),float(C),A)))<1e-18
        count += 1
assert count==64
for bad in [text.replace('2 normal 72814 full','2 normal 72814 other',1),
            text+'\n'+text.splitlines()[1],
            text.replace('1.764623328170958e-06','1.864623328170958e-06',1)]:
    assert bad!=text
    try:
        published(bad)
    except ValueError:
        continue
    raise AssertionError('Bad score export accepted')
print('PASS 32 published normal rows, two opposite response rankings, three damaged inputs')

# Check the existing study's own implementation on the invented endpoints.
import sys
sys.path.insert(0,str(HERE.parent/'texture'))
from branch_loss import decompose
import numpy as np
for (step,tile,method),(E,I,C) in scores.items():
    if tile=='mean':
        continue
    for A in (2e-6,4e-6):
        prediction = np.array([normals(float(E),float(I),A)])
        reference = np.zeros_like(prediction)
        reference[...,2] = 1
        np.testing.assert_allclose(decompose(prediction,reference),[float(E),float(I),float(C)],
                                   rtol=0,atol=1e-18)
doc = (HERE/'ActionBounds.md').read_text()
assert f'{lo*10**6:.8f} to {hi*10**6:.8f}' in doc
assert '| First | 2 | 4 | Full |' in doc and '| Second | 4 | 2 | Offset |' in doc
print('PASS original interaction scorer on 64 constructed examples and printed bounds')
