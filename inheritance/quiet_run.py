"""Adjacent threshold witnesses under two possible shared goals."""
from fractions import Fraction as F

T = F(217,2)
Q = F(3,4)
R = F(1,6)


def contains(x,d):
    return T-d<=x<T


def persist(x,d,goal):
    if goal==108:
        return T+R-d<=x<T
    if goal==109:
        return T-d<=x<T-R
    raise ValueError('endpoint goal required')


def possible(n):
    # Pull the cut back to the initial half-open interval.
    cut = T
    for _ in range(n):
        goal = 108 if cut<=108+Q else 109
        cut = (4*cut-goal)/3
    return 108<cut<=109


def rows():
    # Keep the exact reachable lower states only while adjacency is possible.
    reachable = {F(108)}
    d = F(1)
    for n in range(13):
        both = d>R and any(persist(x,d,g) for x in reachable for g in (108,109))
        yield n,possible(n),possible(n+1),both
        d *= Q
        if d>R:
            reachable = {(3*x+g)/4 for x in reachable for g in (108,109)}


def report():
    records = list(rows())
    print('pointwise',sum(row[1] for row in records),sum(row[2] for row in records))
    print('both',*(n for n,_,_,ok in records if ok))
    print('first absent',next(n for n,_,_,ok in records if not ok))
    print('gap bound begins',next(n for n,_,_,_ in records if Q**n<=R))


if __name__=='__main__':
    report()
