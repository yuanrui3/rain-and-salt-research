"""Reject a swapped verdict and false intervals with unchanged labels."""
from pathlib import Path
from fractions import Fraction as Q
import verify_transfer as check


def test():
    first = Path(__file__).with_name('transfer.txt').read_text().splitlines()[0]
    method,event,e,x,m,*bounds,decision = first.split()
    assert (event,e,x,m)==('Dry','1','-6','levels')
    spans = ((Q(3,4),Q(1)),)
    record = [*map(int,bounds),decision]
    check.audit(method,event,spans,tuple(record))
    for idx,value in ((-1,'win' if decision!='win' else 'loss'),
                      (3,record[3]+10**13),(7,-1),(9,1-record[9])):
        copy = record.copy()
        copy[idx] = value
        try:
            check.audit(method,event,spans,tuple(copy))
        except AssertionError:
            continue
        raise AssertionError('missed deliberate report corruption')
    # A feasible interior point invalidates the endpoint-only shortcut.
    with_three = ((Q(0),Q(0)),(Q(3,8),Q(3,8)),(Q(9,10),Q(9,10)))
    assert with_three in dict(check.run.study.reports()).values()
    assert check.has_interior(with_three)
    assert not check.has_interior(with_three[::2])
    assert not check.has_interior(with_three[:1])
    assert check.has_interior(((Q(0),Q(1)),))
    print('PASS isolated interior history and endpoint-only controls')
    print('PASS verdict, upper error, lower error and certificate mutations')


if __name__ == '__main__':
    test()
