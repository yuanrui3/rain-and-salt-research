"""Cases distinguishing aggregate bounds, with no trajectory imports."""
from math import sqrt,dist
from circle_field import bounds,POLE,known,MARGIN

K = POLE
A = (.6,0.,.8)
BLANK = (K,K,0,0,None)


def check(rows):
    padded = rows+[BLANK]*(221-len(rows))
    values,counts = bounds(padded)
    reversed_rows = [(b,a,j,i,r) for a,b,i,j,r in reversed(padded)]
    assert bounds(reversed_rows)==(values,counts)
    return values,counts


def run():
    assert check([])==((0.,)*7,(0,)*5)
    values,counts = check([(K,A,1,1,None)])
    assert all(abs(v+.4/221)<1e-15 for v in values[3:])
    assert counts==(0,)*5
    # The length-only bound sees a potentially large projection.
    # The known error is antiparallel to the other decoded normal.
    direction = (-.6/sqrt(.4),0.,.2/sqrt(.4))
    vals,counts = check([(A,direction,1,0,.5)])
    assert vals[6]<-MARGIN<vals[4] and abs(vals[5]-vals[6])<1e-15
    # Disjoint supports. Pooling loses the absence of any cross term.
    vals,counts = check([(A,A,1,0,0.),(K,K,1,0,.75)])
    assert vals[4]<-MARGIN<vals[3] and abs(vals[6]-vals[4])<1e-15
    # A constrained upward case with strict change in the same decision.
    vals,counts = check([(A,K,1,0,.323)])
    assert vals[6]<-MARGIN<vals[4] and counts==(1,1,0,0,0)
    # The actual unflagged normal may be A. Verify inclusion directly.
    r = dist(K,A)
    vals,counts = check([(A,K,1,0,r)])
    delta = r*r-dist((.6,0.,-.2),(-.6,0.,.2))**2
    assert vals[5]-1e-14<=delta/221<=vals[6]+1e-14
    for bad in [(K,A,1,0,None),(K,A,0,0,0.),(K,A,1,1,0.),(K,A,2,0,.5)]:
        try:
            known(*bad)
        except ValueError:
            continue
        raise AssertionError('bad mask or radius accepted')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
    print('PASS empty, known, disjoint, spherical and invalid controls')
