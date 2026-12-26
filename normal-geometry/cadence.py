"""Observation schedules with both endpoints mandatory."""
def schedules(last,stride):
    if not 1<=stride<=last:
        raise ValueError('Invalid stride')
    return [{0,last,*range(p,last,stride)} for p in range(stride)]


def counts(changes,last,stride):
    plans = schedules(last,stride)
    assert set.union(*plans)==set(range(last+1))
    assert all({0,last}<=s for s in plans)
    base = 1
    extra = [0]*stride
    for times in changes:
        if 0 in times or last in times:
            base += 1
        else:
            for p in {k%stride for k in times}:
                extra[p] += 1
    return [base+z for z in extra]


def union_counts(changes,last,stride):
    ids = [set() for _ in range(last+1)]
    for j,row in enumerate(changes):
        for t in row:
            ids[t].add(j)
    return [1+len(set.union(*(ids[t] for t in plan))) for plan in schedules(last,stride)]


def summary(values,limit):
    lo,hi = min(values),max(values)
    return lo,values.index(lo),hi,values.index(hi),sum(v<=limit for v in values)
