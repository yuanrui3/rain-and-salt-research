"""Exact support sensitivity to one common acquisition delay."""
from dataclasses import dataclass, replace
from fractions import Fraction as Q

from sampling import audit, distance, validate


@dataclass(frozen=True)
class Range:
    minimum: Q
    minimum_at: Q
    supremum: Q
    maximum_at: Q | None


def shift(reading, factor, ticks):
    return replace(reading,taps=tuple(
        replace(t,start=t.start*factor+ticks,stop=t.stop*factor+ticks)
        for t in reading.taps))


def disparity(reference, prediction, delay):
    # Keep integer support coordinates on a common finer clock.
    n,d = delay.numerator,delay.denominator
    return distance(shift(reference,d,0),shift(prediction,d,n))


def bounds(matches, lower, upper):
    """One common real delay, in ticks, added to every prediction."""
    if type(lower) is not int or type(upper) is not int or lower>upper:
        raise ValueError('ordered integer limits required')
    matches = tuple(matches)
    audit(matches)
    if len({validate(m.reference) for m in matches})!=1:
        raise ValueError('one acquisition, surface, clock and quantity required')
    pairs = {(m.source_id,model):(m.reference,p)
             for m in matches for model,p in m.predictions}
    cuts = {Q(lower),Q(upper)}
    for a,b in pairs.values():
        for x in a.taps:
            for y in b.taps:
                if x.site==y.site:
                    cuts.update(Q(i-j) for i in (x.start,x.stop) for j in (y.start,y.stop)
                                if lower<=i-j<=upper)
    cuts = sorted(cuts)

    def values(s):
        v = {key:disparity(a,b,s) for key,(a,b) in pairs.items()}
        v[None] = sum(v.values())/len(v)
        return v

    keys = [*pairs,None]
    points = {s:values(s) for s in cuts}
    limits = {key:[] for key in keys}
    for left,right in zip(cuts,cuts[1:]):
        a,b = (2*left+right)/3,(left+2*right)/3
        u,v = values(a),values(b)
        points[a],points[b] = u,v
        for key in keys:
            lo,hi = 2*u[key]-v[key],2*v[key]-u[key]
            assert points[left][key]<=lo<=1 and points[right][key]<=hi<=1
            limits[key].extend((lo,hi))
    result = {}
    for key in keys:
        actual = [(v[key],s) for s,v in points.items()]
        low,at = min(actual)
        high = max([x for x,s in actual]+limits[key])
        attained = min((s for x,s in actual if x==high),default=None)
        result[key] = Range(low,at,high,attained)
    return result
