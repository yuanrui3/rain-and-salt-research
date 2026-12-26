"""Integrate sparse state substitutions on a complete uniform initial interval."""
from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction as Q


def local_substitutions(cuts,steps,records):
    # At a fixed time, each monotone switch happens at x for the reference.
    # For replay it happens at the right edge of the last record restoring
    # a heat below x. Several switches can share that edge.
    ends,centers = zip(*records,strict=True)
    if ends[0]<0 or ends[-1]!=1 or any(a>=b for a,b in zip(ends,ends[1:])):
        raise ValueError('Expected a partition')
    if centers[0]<0 or centers[-1]>1 or tuple(sorted(centers))!=centers:
        raise ValueError('Unordered reconstruction')
    groups = defaultdict(list)
    last = Q(0)
    for (lo,hi),step in zip(cuts,steps,strict=True):
        assert last<lo<=hi<1
        last = hi
        j = bisect_left(centers,lo)
        assert (j==len(centers) or centers[j]>hi)
        delayed = ends[j-1] if j else Q(0)
        x = (lo+hi)/2
        for k,a,b in step:
            groups[k].append((x,0,a,b))
            groups[k].append((delayed,1,a,b))
    result = defaultdict(Q)
    for events in groups.values():
        state = [events[0][2]]*2
        left = Q(0)
        # Stable sorting preserves the order of multiple decoded switches.
        for x,channel,a,b in sorted(events,key=lambda e:e[0]):
            if state[0]!=state[1] and x>left:
                result[tuple(state)] += x-left
            assert state[channel]==a
            state[channel] = b
            left = x
        assert state[0]==state[1]
    return dict(result)


def global_substitutions(cuts,steps,records,initial):
    # Independent sweep in heat order. Change the predicted state by replaying
    # the reference changes up to each record's representative.
    state = list(initial)
    prediction = list(initial)
    differing = set()
    j = i = 0
    result = defaultdict(Q)
    left = Q(0)
    def apply(values,step):
        for k,a,b in step:
            assert values[k]==a
            values[k]=b
            if state[k]==prediction[k]:
                differing.discard(k)
            else:
                differing.add(k)
    for right,center in records:
        while j<len(cuts) and cuts[j][1]<center:
            apply(prediction,steps[j])
            j += 1
        assert j==len(cuts) or cuts[j][0]>center
        while left<right:
            crosses = i<len(cuts) and cuts[i][1]<right
            stop = sum(cuts[i],Q(0))/2 if crosses else right
            if not crosses and i<len(cuts):
                assert right<cuts[i][0]
            assert left<stop
            for k in differing:
                result[state[k],prediction[k]] += stop-left
            if crosses:
                apply(state,steps[i])
                i += 1
            left = stop
    assert i==len(cuts) and left==1
    return dict(result)
