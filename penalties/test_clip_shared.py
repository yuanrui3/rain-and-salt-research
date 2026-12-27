"""Enumerate feasible integer changes without the interval reduction."""
from itertools import product
from clip_shared import cell,fixture,evaluate


def exhaustive(row,r,cap):
    def readings(x):
        return {min(cap,max(0,x+i)) for i in range(-r,r+1)}
    def contrasts(a,b):
        return {x-y for x,y in product(readings(a),readings(b))}
    t,p,q,u,v = [contrasts(a,b) for a,b in zip(row[::2],row[1::2])]
    def minimum(x,y,z):
        return min((a-x)**2-(b-x)**2 for a,b in product(y,z))
    costs = [(minimum(x,p,u),minimum(x,q,v)) for x in t]
    return min(a+b for a,b in costs),sum(map(min,zip(*costs)))


def test():
    changed = 0
    for row in product((0,3),repeat=10):
        for r in (0,1):
            a,b = exhaustive(row,r,3)
            assert (a,b)==cell(row,r,3,True)
            changed += int(a>b)
    assert changed>0
    unit,data = fixture()
    a,b,n = evaluate(unit,data,8938,True)
    assert b<0<a and n==1752
    assert evaluate(unit,data,8939,True)[0]<0


if __name__=='__main__':
    test()
