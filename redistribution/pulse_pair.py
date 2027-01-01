"""Exact worst regret for two routes and home under one shared rain bias."""
from collections import defaultdict
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from margin_transfer import check


def increase(masses,eta):
    """Maximize a linear contrast under total variation on its original support."""
    active=sorted(d for d,w in masses.items() if w)
    assert min(masses.values())>=0 and sum(masses.values())==1
    total=sum(d*w for d,w in masses.items())
    for d in active[:-1]:
        move=min(masses[d],eta)
        total+=move*(active[-1]-d)
        eta-=move
    return total


def values(mask):
    return 0,2*(mask&1)-1,2*((mask>>1)&1)-1


def rank(weights,windows,domain,back,sunset,eta):
    """Actions 0 home, 1 A, 2 B. Alphabetical order A before B."""
    check(weights,eta)
    lo,hi=domain
    if len(back)!=2 or len(windows)!=2 or not lo<=0<=hi:
        raise ValueError('require two routes and a nominal bias of zero')
    order=[0]+sorted([i for i in (1,2) if back[i-1]<sunset],key=lambda i:(back[i-1],i))
    events=defaultdict(lambda:[[],[]])
    events[lo]
    events[hi]
    scores=[0,0,0]
    for route in order[1:]:
        row=windows[route-1]
        if len(row)!=len(weights):
            raise ValueError('incomplete visit')
        for j,window in enumerate(row):
            if window is None:
                scores[route]-=weights[j]
                continue
            a,b=window
            if not lo<=a<=b<=hi:
                raise ValueError('outside bias domain')
            scores[route]+=weights[j]*(1 if a<=0<=b else -1)
            events[a][0].append((j,route))
            events[b][1].append((j,route))
    selected=max(order,key=scores.__getitem__)
    masks=[0]*len(weights)
    bins=[1,0,0,0]
    worst={k:None for k in order if k!=selected}

    def toggle(j,route):
        bins[masks[j]]-=weights[j]
        masks[j]^=route
        bins[masks[j]]+=weights[j]

    def assess(t,side):
        for challenger in worst:
            totals=defaultdict(int)
            for mask,mass in enumerate(bins):
                v=values(mask)
                totals[v[challenger]-v[selected]]+=mass
            score=increase(totals,eta)
            if worst[challenger] is None or score>worst[challenger][0]:
                worst[challenger]=(score,t,side)

    for t,(starts,ends) in sorted(events.items()):
        for j,route in starts:
            toggle(j,route)
        assess(t,'point')
        for j,route in ends:
            toggle(j,route)
        if t<hi:
            assess(t,'right')
    assert bins==[1,0,0,0] and not any(masks)
    stable=all(d<0 or (d==0 and order.index(k)>order.index(selected))
               for k,(d,_,_) in worst.items())
    regret=max([0]+[x[0] for x in worst.values()])
    return selected,stable,regret,worst
