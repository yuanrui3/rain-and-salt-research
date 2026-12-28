"""Sign certificate for a line projectivity, independent of vertex fitting."""
from itertools import product
from fractions import Fraction as F
from pathlib import Path
from contact_projection import check

def residual(row):
    a,b,c,d=row
    return 3*(b-a)*(d-c)-(c-a)*(d-b)


def compatible(data,noise):
    # A multilinear polynomial is a convex combination of corner values.
    # Adjacent intervals are disjoint, so the order is invariant.
    assert all(a+noise<b-noise for a,b in zip(data,data[1:]))
    values = [residual([v+delta for v,delta in zip(data,shifts)])
              for shifts in product((-noise,noise),repeat=4)]
    return min(values)<=0<=max(values)


HERE = Path(__file__).resolve().parent


def main():
    prior = (HERE.parent/'contact/PilotResults.md').read_text()
    assert '209.903 µm' in prior and 'No image was rendered' in prior
    lines=(HERE/'contact-projection.txt').read_text().splitlines()[1:]
    assert len(lines)==36
    for line in lines:
        D,s,t,e,bound,same,three,two=line.split()
        D,s,e=int(D),F(s),F(e)
        c={F(0):F(1),F(3,5):F(4,5),F(4,5):F(3,5)}[s]
        # The height shift is the angle to the displaced target,
        # projected to the focal plane by the tangent of that angle.
        angle_tangent=209903*s/(D*10**6+209903*c)
        shift=1920*angle_tangent
        anchors=[1920*c*x/(D-x*s) for x in (-100,50,100)]
        assert abs(shift-F(t))<=F(1,2*10**9)
        assert (same=='overlap')==(shift<=2*e)
        assert (three=='overlap')==compatible([anchors[0],shift,*anchors[1:]],2*e)
        assert two=='overlap'
    count=0
    for D,s,c,e in product((300,400,800,2100,4200),(F(5,13),F(12,13)),(F(5,13),F(12,13)),(F(0),F(1,20),F(1,10))):
        if s==c:
            continue
        xs=tuple(1920*c*x/(D-x*s) for x in (-100,50,100))
        top=check(xs,F(0),e)[2]+2*e
        for shift in (top,top+F(1,10**15)):
            agree=compatible([xs[0],shift,*xs[1:]],2*e)
            assert agree==(shift==top)==check(xs,shift,e)[1]
            count+=1
    print('PASS',len(lines),'archived and',count,'boundary decisions')

if __name__=='__main__':
    main()
