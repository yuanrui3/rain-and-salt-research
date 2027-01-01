"""Retrospective misalignment counts. No output scores or maneuver commands."""
from bisect import bisect_left, bisect_right
from collections import Counter
from align import audit


def closest(times,t):
    i=bisect_left(times,t)
    if i==0:
        return 0
    if i==len(times) or t-times[i-1]<=times[i]-t:
        return i-1
    return i


def pairing(narrow,wide,models):
    streams=(narrow,wide)
    if not models or not narrow or not wide:
        raise ValueError('need a full segment with both road cameras')
    for rows in (*streams,models):
        if any(a.frame>=b.frame or a.logged>=b.logged or a.eof>=b.eof
               for a,b in zip(rows,rows[1:])):
            raise ValueError('order or duplicate')
    if any(a.frame>=b.frame or a.extra>=b.extra for a,b in zip(models,models[1:])):
        raise ValueError('model IDs out of order')
    if any(a.sof>=b.sof for rows in streams for a,b in zip(rows,rows[1:])):
        raise ValueError('camera start time order')
    ids=[{c.frame:i for i,c in enumerate(rows)} for rows in streams]
    clock=[[c.logged for c in rows] for rows in streams]
    by_end={c.eof:i for i,c in enumerate(narrow)}
    wide_starts=[c.sof for c in wide]
    unmatched=Counter()
    shifts=Counter()
    stats={method:{'different':0,'missing':0,'later':0,'same':0} for method in
           ('ordinal','nearest_message','as_of_message','exposure_clock')}
    for i,m in enumerate(models):
        key=m.frame,m.extra
        where=tuple(d.get(k) for d,k in zip(ids,key))
        if None in where:
            edge='first' if i==0 else 'last' if i==len(models)-1 else 'interior'
            for name,rows,k,j in zip(('narrow','wide'),streams,key,where):
                if j is None:
                    location='before' if k<rows[0].frame else 'after' if k>rows[-1].frame else 'inside'
                    unmatched[edge+'_'+name+'_'+location]+=1
            continue
        j,k=where
        if audit([narrow[j]],[wide[k]],[m])['accepted']!=1:
            continue
        shifts[(j-i,k-i)]+=1
        t=m.logged
        idx=by_end[m.eof]
        methods={'ordinal':(i,i),
                 'nearest_message':tuple(closest(ts,t) for ts in clock),
                 'as_of_message':tuple(bisect_right(ts,t)-1 for ts in clock),
                 'exposure_clock':(idx,closest(wide_starts,narrow[idx].sof))}
        for method,indices in methods.items():
            result=stats[method]
            if any(not 0<=pos<len(rows) for rows,pos in zip(streams,indices)):
                result['missing']+=1
                continue
            result['same' if indices==where else 'different']+=1
            if any(rows[pos].logged>t for rows,pos in zip(streams,indices)):
                result['later']+=1
    total=audit(narrow,wide,models)['accepted']
    if sum(shifts.values())!=total or any(r['same']+r['different']+r['missing']!=total for r in stats.values()):
        raise ValueError('different denominator')
    return {'eligible':total,'camera_minus_model_index':sorted((*k,v) for k,v in shifts.items()),
            'unmatched':dict(unmatched),'methods':stats}
