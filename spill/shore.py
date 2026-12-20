"""Exact bounded storage and the last wetting time on a synthetic bank."""
from fractions import Fraction as F
from itertools import permutations
from typing import NamedTuple

from storage import sequence, step

HEIGHTS = tuple(F(2*i+1,8) for i in range(16))
EVENTS = (-2,-2,0,0,2,2)
CAPACITY = 4


class Result(NamedTuple):
    key: tuple
    profile: tuple
    records: tuple


def histories():
    return sorted(set(permutations(EVENTS)))


def direct(events, heights=HEIGHTS):
    """Independent full replay. Update each site after each event."""
    volume = spill = unmet = 0
    values = [F(0)]*len(heights)
    levels = []
    for q in events:
        volume += q
        if volume > CAPACITY:
            spill += volume-CAPACITY
            volume = CAPACITY
        elif volume < 0:
            unmet -= volume
            volume = 0
        levels.append(volume)
        values = [F(1) if h <= volume else m/2
                  for h,m in zip(heights,values,strict=True)]
        assert all(a>=b for a,b in zip(values,values[1:]))
        assert all(m==1 for h,m in zip(heights,values,strict=True) if h<=volume)
    assert volume+spill-unmet == sum(events)
    return (volume,spill,unmet,max(levels)),tuple(values),levels


def combine(older,newer):
    """Both lists run forward in time, decreasing strictly in level."""
    if not newer:
        return older
    return tuple(pair for pair in older if pair[1] > newer[0][1])+newer


def block(events,start,volume,minimum):
    levels = []
    for tick,q in enumerate(events,start+1):
        volume = step(CAPACITY,q).read(CAPACITY,volume)[0]
        levels.append((tick,volume))
    records = []
    for pair in reversed(levels):
        if pair[1] >= minimum and (not records or pair[1] > records[-1][1]):
            records.append(pair)
    return tuple(reversed(records)),max(h for _,h in levels)


def decode(records,stop,heights):
    def value(h):
        for tick,level in reversed(records):
            if level >= h:
                return F(1,2**(stop-tick))
        return F(0)
    return tuple(map(value,heights))


def replay(events,mask,heights=HEIGHTS):
    """A bit at j requests a split after event j+1."""
    if not events or not 0<=mask<2**(len(events)-1):
        raise ValueError('invalid schedule')
    volume = spill = unmet = peak = start = 0
    records = ()
    for end in range(1,len(events)+1):
        if end != len(events) and not mask & (1<<(end-1)):
            continue
        chunk = events[start:end]
        recent,high = block(chunk,start,volume,min(heights))
        volume,s,u = sequence(CAPACITY,chunk).read(CAPACITY,volume)
        peak = max(peak,high)
        spill += s
        unmet += u
        records = combine(records,recent)
        start = end
    return Result((volume,spill,unmet,peak),decode(records,len(events),heights),records)


def verify(events,heights=HEIGHTS):
    key,profile,levels = direct(events,heights)
    exact = tuple((j,v) for j,v in enumerate(levels,1)
                  if v>=min(heights) and all(v>y for y in levels[j:]))
    reference = Result(key,profile,exact)
    for mask in range(2**(len(events)-1)):
        assert replay(events,mask,heights) == reference
    return reference
