"""Audit context provenance and certify simultaneous weather-order guarantees."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy
import numpy as np
from rank_time import panels
from rank_budget import data_for
from rank_graph import SEVEN,inverse
from rank_unknown import propagate,sweep
from rank_gain_check import byte,L,U
from ring_matching import match,realize


def information(keys):
    a,b = map(Counter,keys)
    return sum(max(a[k],b[k]) for k in a.keys()|b.keys())


def records(raw):
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    states = study['observations']()
    model = study['load_model']()
    clocks = (120,15,85,155,225)
    assert clocks==(120,*(120+v for v in study['OFFSETS']))
    names = ('AB','BA')
    keys = [[],[]]
    for h,name in enumerate(names):
        for t,s,parts,mode in product(sorted(clocks),range(16),(1,4,0),('reference','neural')):
            index = len(keys[h])
            keys[h].append((t,s,parts,mode))
            frost = states[(1,4,0).index(parts),clocks.index(t),h]
            assert abs(frost-study['scalar'](name,parts,t)[1])<1e-12
            mat = study['evaluate'](study['UV'],.85*frost,s,1,model,mode)
            values = study['shade'](mat).flatten()
            assert len(values)==64
            for p,v in enumerate(values):
                x = F(float(v))
                assert tuple(raw[h,index,p])==(x*F(99,100),x*F(101,100))
    assert keys[0]==keys[1] and len(set(keys[0]))==480
    assert information(keys)==480
    leaked = [[(h,k) for k in row] for h,row in enumerate(keys)]
    assert information(leaked)==960
    corrupt = [keys[0],[(t,s,1,m) for t,s,_,m in keys[1]]]
    assert information(corrupt)==800
    print('metadata_only',information(keys),'leak',information(leaked),
          'forced_one_step_BA',information(corrupt))
    return keys[0]


def exact(x,y):
    # Check the start of every constant-code interval, including endpoint ties.
    events = {L,U}
    for v in (x,y):
        for z in v.flat:
            for k in range(byte(L*z)+1,byte(U*z)+1):
                events.add(F(2*k-1,510)/z)
    for g in sorted(events):
        if all(byte(g*max(a,c))<=byte(g*min(b,d))
               for (a,b),(c,d) in zip(x,y,strict=True)):
            return g,g
    return None


def witness(x,y,g,h):
    assert L<=g<=U and L<=h<=U
    for (a,b),(c,d) in zip(x,y,strict=True):
        v = max(byte(g*a),byte(h*c))
        realize(v,(g*a,g*b))
        realize(v,(h*c,h*d))


def collisions(raw):
    shared = inverse(raw,SEVEN)
    exact_set,unknown = set(),set()
    ok = np.ones((480,480),bool)
    for p in SEVEN:
        lo = np.array([[byte(x*L) for x in row] for row in raw[:,:,p,0]])
        hi = np.array([[byte(x*U) for x in row] for row in raw[:,:,p,1]])
        ok &= (lo[0,:,None]<=hi[1])&(lo[1]<=hi[0,:,None])
    for i,j in np.argwhere(ok):
        x,y = raw[0,i,list(SEVEN)],raw[1,j,list(SEVEN)]
        pair = int(i),int(j)
        both = exact(x,y)
        if both:
            witness(x,y,*both)
            exact_set.add(pair)
        free = propagate(x,y)
        assert bool(free)==sweep(x,y)
        if free:
            witness(x,y,*free)
            unknown.add(pair)
    assert exact_set==shared and shared<=unknown
    return shared,unknown


def certificate(n,pairs):
    rows = [[] for _ in range(n)]
    for i,j in sorted(pairs):
        rows[i].append(j)
    matching = match(rows)
    assert len(set(matching.values()))==len(matching)
    assert all(p in pairs for p in matching.items())
    # Construct the cover from the opposite direction to the matching routine.
    right = set(range(n))-set(matching.values())
    while True:
        left = {i for i,j in pairs if j in right}
        assert left<=matching.keys()
        more = {matching[i] for i in left}-right
        if not more:
            break
        right.update(more)
    cover = set(range(n))-right
    assert all(i in left or j in cover for i,j in pairs)
    loss = len(left)+len(cover)
    assert loss==len(matching)
    return len(pairs),len({i for i,j in pairs}),len({j for i,j in pairs}),loss,2*n-loss


def main():
    assert certificate(3,set())==(0,0,0,0,6)
    assert certificate(3,{(0,j) for j in range(3)})==(3,1,3,1,5)
    assert certificate(3,{(i,i) for i in range(3)})==(3,3,3,3,3)
    raw = data_for(panels())
    keys = records(raw)
    print('gain label edges AB_incident BA_incident loss guaranteed')
    for gain,pairs in zip(('known','unknown'),collisions(raw),strict=True):
        for name,f in [('none',lambda k:0),('flag',lambda k:k[2]==1),
                       ('schedule',lambda k:k[2]),('time',lambda k:k[0])]:
            equal = {(i,j) for i,j in pairs if f(keys[i])==f(keys[j])}
            print(gain,name,*certificate(480,equal))


if __name__=='__main__':
    main()
