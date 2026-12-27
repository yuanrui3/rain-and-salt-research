"""Threshold crossings, common targets and independent interval checks."""
from itertools import product
from clip_perturb import F,loss,panels


def error(pred,target,c):
    def pair(x):
        return min(x[0],c)-min(x[1],c)
    return pair(pred)-pair(target)


def check():
    # Both signs and zero perturbations around the ceiling, including
    # a single perturbed target shared by the two predictors.
    radius = 2
    crossings = 0
    for row in ((8,10,10,9,11,13),(11,9,9,11,10,10),(0,4,1,7,2,5)):
        for delta in product((-radius,0,radius),repeat=6):
            changed = [x+y for x,y in zip(row,delta)]
            crossings += int(any(x<10<y or y<10<x for x,y in zip(row,changed)))
            terms = []
            for i in (0,2):
                a = error(row[i:i+2],row[4:],10)
                b = error(changed[i:i+2],changed[4:],10)
                assert abs(a-b)<=4*radius
                assert abs(b*b-a*a)<=loss(abs(a),1,radius)
                terms.append((a,b))
            (a,b),(u,v) = terms
            assert abs((b*b-v*v)-(a*a-u*u))<=loss(abs(a)+abs(u),2,radius)
    assert crossings>0
    # Integer scale makes [1/64,1/60] correspond to [60,64].
    arms = [[(2,(58,60,59,55)),(1,(61,62,63,65))],
            [(1,(59,60,65,60)),(2,(64,65,61,64))]]
    records = list(panels(3840,arms))
    assert len(records)==4
    for floor,upper,lo,hi in records:
        l,r = 3840/hi,3840/lo
        for i,g in enumerate(arms):
            expected = sum(n*max(abs(error(x[:2],x[2:],c)) for c in (l,r)) for n,x in g)
            assert upper[i]*3840==expected
        for j in range(11):
            t = l+(r-l)*F(j,10)
            a,b = [sum(n*error(x[:2],x[2:],t)**2 for n,x in g) for g in arms]
            assert floor*3840**2<=a-b


if __name__=='__main__':
    check()
