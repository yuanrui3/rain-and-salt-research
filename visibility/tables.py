"""Summarize reflected-step histories without dropping equalities."""
from collections import Counter
from itertools import product
from math import fsum, sqrt
from inputs import channel, suppression


def shifts(changes):
    if not changes or len(changes)%2:
        raise ValueError('one wet-first and one dry-first branch per pair')
    contrasts = [x-y for x,y in zip(changes[::2],changes[1::2],strict=True)]
    def summarize(v):
        return sum(x!=0 for x in v),sqrt(fsum(float(x*x) for x in v)/len(v))
    return summarize(changes),summarize(contrasts)


def summarize(records):
    # Each record is (interval, early state, late state, reference gate).
    bands = ('first','second','outside')
    states = {band:Counter() for band in (*bands,'all')}
    reasons = Counter()
    depth = []
    changes = {setting:[] for setting in product((False,True),repeat=2)}
    for band,a,b,g in records:
        if band not in bands:
            raise ValueError('invalid interval')
        dp,dr = b[1]-a[1],b[2]-a[2]
        depth.append(dp)
        for group in (states[band],states['all']):
            group['total']+=1
            group['depth']+=int(dp!=0)
            group['rime']+=int(dr!=0)
            group['either']+=int(dp!=0 or dr!=0)
            group['both']+=int(dp!=0 and dr!=0)
        if dp or dr:
            reasons[suppression(a[3],b[3],g)]+=1
        else:
            assert a[3]==b[3]
        for (byte,opened),values in changes.items():
            values.append(channel(a[3],b[3],g,byte,opened))
    assert sum(reasons.values())==states['all']['either']
    for group in states.values():
        assert group['either']==group['depth']+group['rime']-group['both']
    factors = {key:shifts(v) for key,v in changes.items()}
    assert factors[False,True][0][0]==sum(reasons.values())-reasons['same']
    assert factors[True,False][0][0]==reasons['open','different']
    return states,reasons,shifts(depth),factors
