"""Stab eligible calibration-time intervals for fixed noncensored targets."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from contact_slew_decision import boundary,ROOT,records

PLAN = '2183122cccc0922413d67d50faab1f7410de1ecfd00916b2aecbbbe3d2d9ba34'
TIMES = range(2,13)
SETTINGS = tuple(product(('channel','reset'),(F(1,2),1,2,4),range(3)))


def targets():
    for name,(_,views) in records().items():
        y = [v[0] for v in views['signed']]
        for r in range(11):
            original = boundary(y,'channel',r)[0]
            if original not in ('ambiguous','censored'):
                yield name,r,y,original


def constraints(y,r,target,group,s,a):
    left = 1 if target=='never' else int(target)
    cap,e = 20-2*r,2*r
    def segment(t):
        return int(group=='reset' and t>=6)
    intervals = []
    for i in range(max(2,left),13):
        def ok(radius):
            if i==left:
                return abs(y[i])-e-radius>10
            return abs(y[i])+e+radius<=10
        d = cap if segment(i) else min(cap,e+s*(i-1))
        if ok(d):
            continue
        allowed = [t for t in TIMES if segment(t)==segment(i) and ok(a+s*abs(i-t))]
        if not allowed:
            return None
        assert allowed==list(range(allowed[0],allowed[-1]+1))
        intervals.append((allowed[0],allowed[-1]))
    return intervals


def stab(intervals):
    if intervals is None:
        return None
    chosen = []
    for l,h in sorted(intervals,key=lambda pair:pair[1]):
        if not chosen or chosen[-1]<l:
            chosen.append(h)
    return tuple(chosen)


def code(x):
    if x is None:
        return 'impossible'
    return ','.join(map(str,x)) or '-'


def main():
    assert __debug__ and sha256((ROOT/'ContactSlewAnchorPlan.md').read_bytes()).hexdigest()==PLAN
    cases = list(targets())
    assert len(cases)==28
    print('group speed radius case r target minimum schedule')
    summary = []
    for args in SETTINGS:
        all_intervals = []
        count = 0
        for name,r,y,target in cases:
            intervals = constraints(y,r,target,*args)
            chosen = stab(intervals)
            print(*args,name,r,target,'-' if chosen is None else len(chosen),code(chosen))
            if intervals is not None:
                count += 1
                all_intervals.extend(intervals)
        best = stab(all_intervals)
        summary.append((*args,count,len(best),code(best),int(count==len(cases))))
    print('group speed radius feasible common_size common_schedule all')
    for row in summary:
        print(*row)


if __name__=='__main__':
    main()
