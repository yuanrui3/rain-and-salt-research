"""Aggregate retrospective timing only, on an ordered trace of Point and Gap records."""
from bisect import bisect_left,bisect_right
from windows import Point,Gap,MS

NAMES=('available','floor','nearest','linear','held_linear')


def summarize(trace,first_ns,step_ns,count):
    if any(type(x) is not int or x<=0 for x in (first_ns,step_ns,count)):
        raise ValueError('positive integer schedule required')
    records=tuple(trace)
    if not records:
        raise ValueError('missing trace')
    stamps=[]
    good=[]
    issued=[]
    after_gap=False
    for i,r in enumerate(records):
        if (type(r) not in (Point,Gap) or r.segment is None or r.segment is not records[0].segment
                or type(r.ordinal) is not int or r.ordinal!=i or type(r.capture) is not int
                or r.capture<=0 or (i and r.capture<=stamps[-1])):
            raise ValueError('mixed or incomplete trace')
        stamps.append(r.capture)
        if type(r) is Gap:
            after_gap=True
            continue
        if (type(r.available) is not int or r.available<r.capture
                or type(r.run) is not int or r.run<0 or (good and (
                    r.available<=issued[-1] or r.run<good[-1].run or
                    (after_gap and r.run==good[-1].run)))):
            raise ValueError('invalid availability or run sequence')
        if good and r.run==good[-1].run and not 40*MS<=r.capture-good[-1].capture<=60*MS:
            raise ValueError('cadence change without a new run')
        good.append(r)
        issued.append(r.available)
        after_gap=False
    counts={name:dict(rows=0,future_capture=0,unavailable=0,max_wait_ns=0) for name in NAMES}
    used={name:set() for name in NAMES}
    stats=dict(scheduled=count,outside=0,invalid=0,break_between=0,supported=0,no_available=0)
    for i in range(count):
        t=first_ns+i*step_ns
        if t<stamps[0] or t>stamps[-1]:
            stats['outside']+=1
            continue
        j=bisect_left(stamps,t)
        a,b=records[j if stamps[j]==t else j-1],records[j]
        if type(a) is Gap or type(b) is Gap:
            stats['invalid']+=1
            continue
        if a.run!=b.run:
            stats['break_between']+=1
            continue
        stats['supported']+=1
        endpoints=(a,) if a is b else (a,b)
        selected={'floor':(a,),'nearest':(a if t-a.capture<=b.capture-t else b,),
                  'linear':endpoints,'held_linear':endpoints}
        k=bisect_right(issued,t)-1
        if k>=0 and good[k].run==a.run:
            selected['available']=(good[k],)
        else:
            stats['no_available']+=1
        for name,parents in selected.items():
            wait=max(0,max(x.available for x in parents)-t)
            s=counts[name]
            s['rows']+=1
            s['future_capture']+=int(any(x.capture>t for x in parents))
            s['unavailable']+=int(wait>0 and name!='held_linear')
            s['max_wait_ns']=max(wait,s['max_wait_ns'])
            used[name].update(x.ordinal for x in parents)
    for name in NAMES:
        counts[name]['frames']=len(used[name])
    return dict(coverage=stats,methods=counts)
