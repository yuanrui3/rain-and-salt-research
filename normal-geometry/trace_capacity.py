"""Trace cuts for discrete samples and exact delay lists."""
from collections import defaultdict


def cuts(limit,times,delays):
    changes = defaultdict(list)
    for k,t in enumerate(times):
        for channel,values in enumerate(delays):
            for d in values:
                x = t-d
                if 0<=x<limit:
                    changes[x].append((k,channel))
    return sorted(changes.items())


def bits(count):
    if type(count)!=int or count<1:
        raise ValueError('Invalid count')
    return (count-1).bit_length()
