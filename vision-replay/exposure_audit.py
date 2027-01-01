"""Aggregate replay diagnostics. No image, identifier or event time leaves this module."""
from bisect import bisect_right
from collections import Counter
from align import audit
from pairing import closest, pairing


def describe(row,reference,at):
    if row is None:
        return 'missing'
    identity='matched' if row.frame==reference else 'other'
    message='by' if row.logged<=at else 'later'
    if not 0<row.sof<=row.eof<=row.logged:
        phase='bad_clock' if row.valid else 'invalid_clock'
    elif not row.valid:
        phase='invalid'
    elif row.eof<=at:
        phase='ended'
    elif row.sof<=at:
        phase='open'
    else:
        phase='unstarted'
    return '/'.join((identity,message,phase))


def summarize(hist):
    counts=dict(same=0,different=0,missing=0,later=0)
    for pair,n in hist.items():
        if 'missing' in pair:
            counts['missing']+=n
            continue
        key='same' if all(x.startswith('matched/') for x in pair) else 'different'
        counts[key]+=n
        if any('/later/' in x for x in pair):
            counts['later']+=n
    return counts


def inspect(narrow,wide,models):
    # First enforce exactly the original ordering and uniqueness gates.
    baseline=pairing(narrow,wide,models)
    hist={name:Counter() for name in ('reference',*baseline['methods'])}
    streams=narrow,wide
    lookup=[{r.frame:r for r in s} for s in streams]
    logged=[[r.logged for r in s] for s in streams]
    starts=[r.sof for r in wide]
    for i,m in enumerate(models):
        keys=m.frame,m.extra
        left,right=(d.get(key) for d,key in zip(lookup,keys))
        if left is None or right is None or not audit([left],[right],[m])['accepted']:
            continue
        t=m.logged
        # The accepted main frame has the unique exact end timestamp.
        picks={'reference':(left,right),
               'ordinal':tuple(s[i] if i<len(s) else None for s in streams),
               'exposure_clock':(left,wide[closest(starts,left.sof)]),
               'nearest_message':tuple(s[closest(times,t)] for s,times in zip(streams,logged)),
               'as_of_message':tuple(s[bisect_right(times,t)-1] for s,times in zip(streams,logged))}
        # Both streams have an available reference, so the as-of index cannot be negative.
        for method,rows in picks.items():
            pair=tuple(describe(row,key,t) for row,key in zip(rows,keys))
            hist[method][pair]+=1
    n=baseline['eligible']
    if not n or hist['reference']!=Counter({('matched/by/ended',)*2:n}):
        raise ValueError('reference eligibility mismatch')
    for name,counts in baseline['methods'].items():
        if summarize(hist[name])!=counts or sum(hist[name].values())!=n:
            raise ValueError('shortcut counts changed')
    return baseline,{method:[{'narrow':a,'wide':b,'count':k}
                             for (a,b),k in sorted(values.items())]
                     for method,values in hist.items()}
