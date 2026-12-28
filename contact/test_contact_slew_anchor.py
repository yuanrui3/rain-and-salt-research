"""Propagate feasible offset intervals in both directions for every subset."""
from fractions import Fraction as F
from itertools import product
import numpy as np
from contact_slew_anchor import ROOT,records,constraints,stab
from contact_bias_decision import decide

all_masks = np.arange(2048)
selected = np.zeros((13,2048),dtype=bool)
selected[2:] = (all_masks[None,:] & (1<<np.arange(11))[:,None])!=0
sizes = selected.sum(axis=0)


def limits(group,s,a,r):
    # Double all quantities so that even the 1/2 grid is integer.
    rate = int(2*s)
    assert rate==2*s
    cap = 40-4*r
    hi = np.where(selected,min(int(2*a),cap),cap)
    hi[:2] = min(4*r,cap)
    lo = -hi.copy()
    for t in range(1,13):
        if group=='reset' and t==6:
            continue
        lo[t] = np.maximum(lo[t],lo[t-1]-rate)
        hi[t] = np.minimum(hi[t],hi[t-1]+rate)
    for t in range(11,-1,-1):
        if group=='reset' and t==5:
            continue
        lo[t] = np.maximum(lo[t],lo[t+1]-rate)
        hi[t] = np.minimum(hi[t],hi[t+1]+rate)
    assert np.all(lo<=hi)
    return lo,hi


def valid(y,r,target,ranges):
    lo,hi = ranges
    lower = 2*np.array(y)[:,None]-hi-4*r
    upper = 2*np.array(y)[:,None]-lo+4*r
    quiet = (lower>=-20)&(upper<=20)
    if target=='never':
        return quiet[2:].all(axis=0)
    j = int(target)
    return ((lower[j]>20)|(upper[j]<-20)) & quiet[j+1:].all(axis=0)


def check(mask,n,code):
    if not mask.any():
        assert (n,code)==('-','impossible')
        return
    ticks = [] if code=='-' else list(map(int,code.split(',')))
    assert len(ticks)==int(n)==int(sizes[mask].min())
    index = sum(1<<(t-2) for t in ticks)
    assert mask[index] and np.flatnonzero(selected[:,index]).tolist()==ticks


# The possible offset at second 3 with a zero anchor at 4 reaches
# the inclusive quiet boundary exactly when the slew reaches one.
y = [0]*13
y[3] = -11
y[4] = 10
for speed,expected in [(F(1,2),True),(1,False)]:
    assert bool(valid(y,0,'3',limits('channel',speed,0,0))[4])==expected
assert constraints(y,0,'3','channel',1,1) is None
assert stab([(3,5),(4,6),(7,8)])==(5,8)
assert stab([])==()
assert stab(None) is None

rows = (ROOT/'contact-slew-anchor.txt').read_text().splitlines()
assert len(rows)==698
curves = records()
targets = []
for name,(_,views) in curves.items():
    y = [v[0] for v in views['signed']]
    for r in range(11):
        baseline = decide(y,'channel',r)
        if baseline=='never' or baseline.isdigit():
            targets.append((name,y,r,baseline))
assert len(targets)==28
j = 1
for params,summary in zip(product(['channel','reset'],[F(1,2),1,2,4],range(3)),rows[674:],strict=True):
    g,s,a = params
    possible = np.ones(2048,dtype=bool)
    failed = []
    solved = {}
    for name,y,r,target in targets:
        parts = rows[j].split()
        j += 1
        assert parts[:6]==[g,str(s),str(a),name,str(r),target]
        if r not in solved:
            solved[r] = limits(g,s,a,r)
        ok = valid(y,r,target,solved[r])
        check(ok,*parts[6:])
        if ok.any():
            possible &= ok
        else:
            failed.append(name)
    assert failed==(['threshold'] if a else [])
    line = summary.split()
    assert line[:4]==[g,str(s),str(a),str(28-len(failed))]
    check(possible,*line[4:6])
    assert line[6]==str(int(not failed))
assert j==673

# Even an adjacent exact reading cannot constrain the other side of a reset.
example = [0]*13
example[6] = 9
assert constraints(example,0,'never','reset',1,0)[0]==(6,7)
from contextlib import redirect_stdout
from io import StringIO
from contact_slew_anchor import main as anchor_report
with redirect_stdout(StringIO()) as stream:
    anchor_report()
assert stream.getvalue().splitlines()==rows
