"""Exact synthetic clock conversion with separate target, issue and input times."""
from collections import namedtuple
from fractions import Fraction as F
import csv
import sys

MS=1_000_000
LAST=1000*MS
FIRST=1050*MS
CAPTURES=tuple(range(0,4001*MS,50*MS))
OBS={c:int(c<=LAST) for c in CAPTURES}
RULES=('available','floor','nearest','linear','held_linear')
DELAYS=(0,5,25,55)
Row=namedtuple('Row','target issued ready parents value')


def value(weights,observations):
    return sum(w*observations[c] for c,w in weights)


def convert(t,delay,rule):
    left=max(c for c in CAPTURES if c<=t)
    right=min(c for c in CAPTURES if c>=t)
    if rule=='available':
        c=max(c for c in CAPTURES if c+delay<=t)
    elif rule=='floor':
        c=left
    elif rule=='nearest':
        c=min(CAPTURES,key=lambda x:(abs(x-t),x))
    elif rule in ('linear','held_linear'):
        c=left
    else:
        raise ValueError('unknown conversion')
    weights=((c,F(1)),)
    if rule in ('linear','held_linear') and left!=right:
        w=F(t-left,right-left)
        weights=((left,1-w),(right,w))
    ready=max(c+delay for c,_ in weights)
    issued=max(t,ready) if rule=='held_linear' else t
    return Row(t,issued,ready,weights,value(weights,OBS))


def audit(row,delay):
    assert sum(w for _,w in row.parents)==1 and all(w>0 for _,w in row.parents)
    # All as-yet unavailable observations are changed. A balanced mix can cancel,
    # so also perturb just one future parent when one exists.
    later=[c for c,_ in row.parents if c+delay>row.issued]
    assert bool(later)==(row.ready>row.issued)
    changed={c:(1-v if c+delay>row.issued else v) for c,v in OBS.items()}
    if not later:
        assert value(row.parents,changed)==row.value
    else:
        c=later[0]
        assert value(row.parents,{**OBS,c:1-OBS[c]})!=row.value
    return value(row.parents,changed)!=row.value


FIELDS=('delay_ms','phase_ms','rule','rows','unavailable','future_capture','frames',
        'value_changes','decision_changes','suffix_changes','clear_target_ns','clear_issue_ns',
        'clear_evidence_ns','clear_feasible_ns','target_lag_min_ns','target_lag_max_ns',
        'feasible_lag_min_ns','feasible_lag_max_ns')


def measure(d,phase,rule):
    delay=d*MS
    ticks=range((500+phase)*MS,3500*MS,10*MS)
    rows=[convert(t,delay,rule) for t in ticks]
    assert len(rows)==300
    latest=[convert(t,delay,'available').value for t in ticks]
    missing=sum(r.ready>r.issued for r in rows)
    if rule in ('available','held_linear'):
        assert not missing
    future=sum(any(c>r.target for c,_ in r.parents) for r in rows)
    frames=len({c for r in rows for c,_ in r.parents})
    differences=sum(r.value!=v for r,v in zip(rows,latest))
    decisions=sum((2*r.value<1)!=(2*v<1) for r,v in zip(rows,latest))
    mutations=sum(audit(r,delay) for r in rows)
    clear=[r for r in rows if 2*r.value<1]
    target=min(r.target for r in clear)
    issued=min(r.issued for r in clear)
    evidence=min(r.ready for r in clear)
    feasible=min(max(r.ready,r.issued) for r in clear)
    return (d,phase,rule,len(rows),missing,future,frames,differences,decisions,mutations,
            target,issued,evidence,feasible,target-FIRST,target-LAST-1,feasible-FIRST,feasible-LAST-1)


def render(out):
    writer=csv.writer(out,lineterminator='\n')
    writer.writerow(FIELDS)
    for d in DELAYS:
        for phase in range(10):
            for rule in RULES:
                writer.writerow(measure(d,phase,rule))


if __name__=='__main__':
    assert __debug__
    render(sys.stdout)
