"""Two visits with a shared physical correction and disconnected success sets."""
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pulse_pair import increase, values


def canonical(parts, domain):
    lo,hi=map(F,domain)
    if hi<lo:
        raise ValueError("reversed domain")
    kept=[]
    for pair in parts:
        a,b=map(F,pair)
        if a>b:
            raise ValueError("reversed window")
        if a<=hi and b>=lo:
            kept.append((max(a,lo),min(b,hi)))
    out=[]
    for a,b in sorted(kept):
        if out and a<=out[-1][1]:
            out[-1]=(out[-1][0],max(b,out[-1][1]))
        else:
            out.append((a,b))
    return tuple(out)


def rank(weights,windows,domain,back,sunset,eta):
    """Returns choice, stability, maximum regret and each challenger's first witness."""
    w=tuple(map(F,weights))
    lo,hi=map(F,domain)
    eta=F(eta)
    if sum(w)!=1 or min(w)<0 or not 0<=eta<=1:
        raise ValueError("invalid mass or radius")
    if len(back)!=2 or len(windows)!=2 or not lo<=0<=hi:
        raise ValueError("need two visits and zero in the domain")
    eligible=[i for i in (1,2) if back[i-1]<sunset]
    order=[0]+sorted(eligible,key=lambda i:(back[i-1],i))
    scores=[0,-1,-1]
    events=defaultdict(lambda: [[],[]])
    events[lo]
    events[hi]
    for i,row in enumerate(windows,1):
        if len(row)!=len(w):
            raise ValueError("one list per member")
        for j,parts in enumerate(row):
            spans=canonical(parts,(lo,hi))
            if not w[j] or i not in eligible:
                continue
            for a,b in spans:
                if a<=0<=b:
                    scores[i]+=2*w[j]
                events[a][0].append((j,i))
                events[b][1].append((j,i))
    pick=max(order,key=scores.__getitem__)
    worst={k:None for k in order if k!=pick}
    bins=[F(1),0,0,0]
    state=[0]*len(w)

    def edge(j,i,enter):
        m=state[j]
        assert bool(m&i)!=enter
        bins[m]-=w[j]
        state[j]=m^i
        bins[m^i]+=w[j]

    def record(t,side):
        for k in worst:
            masses=defaultdict(int)
            for mask,mass in enumerate(bins):
                v=values(mask)
                masses[v[k]-v[pick]]+=mass
            gain=increase(masses,eta)
            if worst[k] is None or gain>worst[k][0]:
                worst[k]=(gain,t,side)

    for t,(starts,ends) in sorted(events.items()):
        for j,i in starts:
            edge(j,i,True)
        record(t,'point')
        for j,i in ends:
            edge(j,i,False)
        if t<hi:
            record(t,'right')
    assert bins==[1,0,0,0] and not any(state)
    stable=all(d<0 or (d==0 and order.index(k)>order.index(pick))
               for k,(d,_,_) in worst.items())
    return pick,stable,max([0]+[x[0] for x in worst.values()]),worst
