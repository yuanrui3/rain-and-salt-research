"""A complete invented tile with identical endpoint and interaction scores."""
import sys
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from response_study import score_tile
sys.path.append(str(Path(__file__).resolve().parents[1]/'heat-action'))
from action_bounds import normals

# Four distinct invented input labels. No original states or texture payloads.
def tile(points):
    return np.broadcast_to(np.tile(points,(512,1))[:,None,:],(2048,64,4))


def layout(x):
    return x.reshape(512,4,64,x.shape[-1]).transpose(0,2,1,3)


adapter = SimpleNamespace(CHANNELS={'normal':slice(0,3),'roughness':slice(3,4)},branch=layout)
target = tile([[0,0,1,.5]]*4)
methods = ('full','offset')
repairs = {(2,1,m):(0,0) for m in methods}
E,I = .125,.25
outputs = []
for name,A in zip(methods,(.125,.25)):
    # Equal squared scalar endpoint loss and no interaction in both cases.
    values = [.25,.75,.25,.75] if name=='full' else [.75]*4
    x = tile([[*n,y] for n,y in zip(normals(E,I,A),values)])
    outputs.append((name,(x,x.copy(),(0,0))))
got = score_tile(2,1,target,target,outputs,repairs,adapter)
for name,A in zip(methods,(.125,.25)):
    for row in got[2,'normal',1,name]:
        np.testing.assert_allclose(row,[E,I,A,A,A,A-I/4],atol=1e-12,rtol=0)
    r = .25 if name=='full' else 0.
    for row in got[2,'roughness',1,name]:
        np.testing.assert_allclose(row,[.0625,0,r,r,r,r],atol=1e-12,rtol=0)

x,y,_ = outputs[0][1]
broken = y.copy()
broken[1,0,3] = .5
n = 0
for changed in [outputs[:1],outputs+[outputs[0]],
                [('full',(x,y,(0,1))),outputs[1]],
                [('full',(x,broken,(0,0))),outputs[1]]]:
    try:
        score_tile(2,1,target,target,changed,repairs,adapter)
    except AssertionError:
        n += 1
assert n==4
print('PASS full-size constructed tile, opposite channel rankings, missing, duplicate, repair and reader controls')
