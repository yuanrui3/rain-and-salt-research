"""Exact sensitivity of a registered scalar average to finite exposures."""
from collections import defaultdict
from fractions import Fraction as Q

from sampling import validate


def rational(x):
    if type(x) not in (int,Q):
        raise ValueError('use integer or rational calibration inputs')
    return Q(x)


def rate_distance(reference,target,rates,delay=0):
    """Sharp change in the average under per-site temporal rate bounds."""
    if validate(reference)!=validate(target):
        raise ValueError('different acquisition, surface, clock or observable')
    delay = rational(delay)
    events = defaultdict(lambda: defaultdict(lambda:[Q(0),Q(0)]))
    for reading,sign,shift in ((reference,1,0),(target,-1,delay)):
        total = sum(t.weight for t in reading.taps)
        for t in reading.taps:
            w = Q(sign*t.weight,total)
            site = events[t.site]
            if t.start==t.stop:
                site[t.start+shift][0] += w
            else:
                density = w/(t.stop-t.start)
                site[t.start+shift][1] += density
                site[t.stop+shift][1] -= density
    if not isinstance(rates,dict) or rates.keys()!=events.keys():
        raise ValueError('one bound per site required')
    result = Q(0)
    for site,updates in events.items():
        rate = rational(rates[site])
        if rate<0:
            raise ValueError('negative rate')
        left = min(updates)
        cumulative = density = area = Q(0)
        for right,(jump,slope) in sorted(updates.items()):
            width = right-left
            end = cumulative+width*density
            a,b = abs(cumulative),abs(end)
            if cumulative*end<0:
                area += width*(a*a+b*b)/(2*(a+b))
            else:
                area += width*(a+b)/2
            cumulative = end+jump
            density += slope
            left = right
        if cumulative or density:
            raise ValueError('unequal spatial weights leave the error unbounded')
        result += area*rate
    return result


def target_band(reference,target,rates,reading,delay):
    """Range for one target given one reference band and a common time offset."""
    low,high = map(rational,reading)
    start,stop = map(rational,delay)
    if low>high or start>stop:
        raise ValueError('reversed limits')
    margin = max(rate_distance(reference,target,rates,t) for t in (start,stop))
    return low-margin,high+margin


def loss_gap(first,second,band):
    """Range of the paired absolute loss gap on a shared target."""
    first,second = rational(first),rational(second)
    low,high = map(rational,band)
    if low>high:
        raise ValueError('reversed band')
    gaps = [abs(first-x)-abs(second-x) for x in (low,high)]
    return min(gaps),max(gaps)
