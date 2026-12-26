"""Direct sequence checks on invented saturated and repeated observations."""
from pathlib import Path
import sys
from differences import history,delta,verify
sys.path.append(str(Path(__file__).resolve().parents[1]/'normal-geometry'))
from effective_trace import symbol


raw = [[(255,4),(40,3),(10,2),(200,0)],
       [(240,4),(40,3),(9,2),(150,0)],
       [(239,4),(40,1),(9,1),(100,0)],
       [(239,3),(40,1),(8,1),(90,0)],
       [(238,3),(39,0),(7,0),(0,0)],
       [(10,3),(30,0),(6,0),(0,0)]]
states = []
for row in raw:
    current = [symbol(*v) for v in row]
    if not states or states[-1]!=current:
        states.append(current)
assert len(states)==5
events = [[(k,x,y) for k,(x,y) in enumerate(zip(l,r,strict=True)) if x!=y]
          for l,r in zip(states,states[1:])]
rows = history(states[0],events)
for i,l in enumerate(states):
    for j,r in enumerate(states):
        changes = delta(events,i,j)
        assert changes=={k:(x,y) for k,(x,y) in enumerate(zip(l,r,strict=True)) if x!=y}
        verify(rows,events,i,j,changes)
for bad in [[],[events[0][0]]*2,[(0,(240,4),(241,4))],[(0,(239,3),(0,0))]]:
    try:
        history(states[0],[bad])
    except ValueError:
        continue
    raise AssertionError('Invalid path accepted')
try:
    verify(rows,events,0,1,delta(events,1,0))
except AssertionError:
    pass
else:
    raise AssertionError('Reversed comparison accepted')
print('PASS 25 ordered comparisons, saturation and invalid histories')
