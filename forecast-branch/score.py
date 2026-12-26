"""Three possible cooling events, one fixed save and a decoder told the weather."""
from fractions import Fraction as Q
import numpy as np
from certificates import certificates
from changes import at_zero,walk
from summary import report
from enclose import isolate,partition,heat_intervals,smooth
from audit_branch import audit,pack
from restart_score import cell,event,scalar_codes


def constants(m,times):
    a = Q(1943+1100*m,8500)
    b = Q(41652,104650)
    d = Q(4,5)*smooth(Q(m,3))
    events = np.array([event(-m,t) for t in times])
    for x,q in zip(cell.rates(events),(-a,b,d,Q(23,100)),strict=True):
        np.testing.assert_allclose(x,float(q),rtol=0,atol=1e-14)
    heats = [Q(i,8) for i in range(9)]
    raw,_ = pack((a,b,d),times,heats)
    for h,expected in zip(heats,raw,strict=True):
        z = np.tile([float(h),0.],(len(times),1))
        trajectory = cell.advance(z,events,0)
        np.testing.assert_array_equal([scalar_codes(*row)[::2] for row in trajectory],expected)
    return a,b,d


def branch(m):
    times = range(0,7201,10)
    rates = constants(m,times)
    limit,roots = isolate(*rates)
    groups = partition(limit,roots,times)
    intervals = list(heat_intervals(*rates[:2],times,roots,groups))
    changes = walk(at_zero(times,roots),groups)
    near = audit(rates,times,groups,intervals,changes)
    chain = [(lo,hi,indices) for (lo,hi),indices in zip(intervals,changes,strict=True) if indices]
    counts = (len(groups)+1,len(chain)+1,sum(len(e)>1 for _,_,e in groups),
              sum(len(indices)>1 for indices in changes),near)
    if m==3:
        assert counts[:2]==(95333,86748)
    return counts,chain


def main():
    details,chains = zip(*(branch(m) for m in (2,3,4)),strict=True)
    results = certificates(chains)
    assert results[2][1]==[(86748,86748),(28916,28916),(17350,17350)]
    print(report(details,*results))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
