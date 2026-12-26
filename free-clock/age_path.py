"""Construct exact changes of the registered input as a function of ice age."""
from fractions import Fraction as Q


def group_events(roots,horizon):
    events = sorted((l,h,c,j) for c,row in enumerate(roots)
                    for j,(l,h) in enumerate(row))
    batches = []
    for lo,hi,c,j in events:
        if not 0<lo<=hi<horizon:
            raise ArithmeticError('Threshold extent unresolved')
        if batches and lo<=batches[-1][1]:
            if not lo==hi==batches[-1][0]==batches[-1][1]:
                raise ArithmeticError('Overlapping threshold enclosures')
            batches[-1][2].append((c,j))
        else:
            batches.append((lo,hi,[(c,j)]))
    return batches


def age_path(roots,horizon,symbol,read):
    batches = group_events(roots,horizon)
    values = [0,0]
    raw = [(0,0)]
    labels = [symbol(0,0)]
    events = []
    indices = []
    previous = Q(0)
    for i,(lo,hi,changes) in enumerate(batches):
        assert read((lo+previous)/2)==tuple(values)
        for c,j in changes:
            if values[c]!=j:
                raise ArithmeticError('Unexpected byte sequence')
            values[c] += 1
        raw.append(tuple(values))
        value = symbol(*values)
        if labels[-1]!=value:
            labels.append(value)
            events.append((lo,hi))
            indices.append(i)
        previous = hi
    assert read((previous+horizon)/2)==read(Q(horizon))==tuple(values)
    return events,labels,raw,indices


def witness_heats(m,roots,index,horizon,delay):
    # Bracket a wall time shared by two initial heats strictly inside cell 0.
    from decimal import Decimal as D
    def dec(x):
        return D(x.numerator)/D(x.denominator)
    groups = group_events(roots,horizon)
    lo,hi = map(dec,groups[index][:2])
    before = dec(groups[index-1][1]) if index else D(0)
    after = dec(groups[index+1][0]) if index+1<len(groups) else D(horizon)
    for k in range(2,102):
        h = Q(1,m*2**k)
        time = (lo+hi)/2+delay(2*h)
        if (time<D(horizon) and before<time-delay(3*h)<lo and
                hi<time-delay(h)<after):
            return h,3*h,time
    raise ArithmeticError('No separated first-cell witness')
