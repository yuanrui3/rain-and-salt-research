"""Test calendar interpretations of the public catalogue. No image reads."""
from datetime import date,timedelta

START = date(2023,9,17)
END = date(2023,10,20)
COUNT = 400
PERIOD = 120
# First numbered observation in each dated highlight and the range endpoints.
ANCHORS = {1:START,4:START,73:date(2023,9,23),277:date(2023,10,10),
           301:date(2023,10,12),339:date(2023,10,15),374:date(2023,10,18),400:END}


def feasible(anchors):
    # Minutes relative to local midnight at the start. Half-open intervals.
    lo,hi = 0,1440
    for frame,day in anchors.items():
        if type(frame) is not int or not 1<=frame<=COUNT:
            raise ValueError('invalid ordinal')
        lower = (day-START).days*1440-(frame-1)*PERIOD
        lo,hi = max(lo,lower),min(hi,lower+1440)
    return (lo,hi) if lo<hi else None


def verify(anchors):
    result = feasible(anchors)
    # All boundaries are integer minutes. Check every possible unit cell.
    valid = [m for m in range(1440) if all(
        START+timedelta(days=(m+(n-1)*PERIOD)//1440)==d for n,d in anchors.items())]
    assert valid==([] if result is None else list(range(*result)))
    return result


def test():
    assert (COUNT-1)*PERIOD==798*60
    assert verify({1:START,400:END})==(0,18*60)
    assert verify(ANCHORS)==(0,18*60)
    assert verify({**ANCHORS,282:ANCHORS[277]})==(0,14*60)
    for first,last in ((277,289),(301,313)):
        assert (last-first)*PERIOD==1440
        assert verify({**ANCHORS,last:ANCHORS[first]}) is None
        assert verify({**ANCHORS,last:ANCHORS[first]+timedelta(days=1)})==(0,18*60)
    print('PASS 798 nominal hours, first-frame interval [0,18) hours, two incompatible same-day assumptions')


if __name__=='__main__':
    test()
