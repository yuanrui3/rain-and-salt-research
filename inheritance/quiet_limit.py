"""Bound the binary64 version of a particular delayed-disagreement family."""
from fractions import Fraction as F
from math import inf, nextafter
import quiet_window as q


def trace(k):
    x = tuple(map(float, q.STARTS))
    g = float(q.goal(k))
    states, codes = [], []
    for _ in range(161):
        states.append(x)
        codes.append(tuple(int(255*(.85*v)+.5) for v in x))
        x = tuple(v+(g-v)*.25 for v in x)
    return states, codes


def report():
    c = float(q.C)
    left = (F(nextafter(c,-inf))+F(c))/2
    right = (F(c)+F(nextafter(c,inf)))/2
    assert left < q.C < q.goal(128) < right
    misses, matches, collapsed, fixed = [], [], [], []
    for k in range(1,129):
        states, codes = trace(k)
        assert states[-2]==states[-1]
        fixed.append(next(i for i in range(160) if states[i]==states[i+1]))
        if float(q.goal(k))==c:
            collapsed.append(k)
        expected = [(108,108)]*(k+1)+[(108,109),(109,109)]
        (matches if codes[:k+3]==expected else misses).append(k)
    assert set(codes)=={(108,108)}
    print('matches',len(matches),'largest',max(matches))
    print('exceptions',*misses)
    print('first collapsed goal',min(collapsed))
    print('latest fixed state',max(fixed))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
