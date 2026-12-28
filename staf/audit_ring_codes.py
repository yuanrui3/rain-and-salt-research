"""Dual certificate by descending from the upper gain cut."""
from fractions import Fraction as Q
from itertools import product
from math import ceil
from ring_codes import rounded, brute, FREE, FIXED
from ring_order import panels


def upper(a,b,m,box):
    lo,hi = box
    bounds = ((hi,True),(hi,True))
    # Work in code units. A strict gain cut exactly at a rounding
    # boundary excludes the new code, unlike an attained upper gain.
    data = [[(x*m*99/100,x*m*101/100) for x in row] for row in (a,b)]
    half = Q(1,2)
    last = None
    while True:
        ceilings = []
        for row,(gain,closed) in zip(data,bounds):
            ceilings.append([int(gain*u+half) if closed else ceil(gain*u-half)
                             for _,u in row])
        goal = list(map(min,*ceilings))
        cuts = tuple(min(old,min(((c+half)/l,False) for (l,_),c in zip(row,goal)))
                     for row,old in zip(data,bounds))
        if min(cuts)<(lo,True):
            return False
        if cuts==bounds:
            for row,(sup,closed) in zip(data,cuts):
                least = max(lo,max((c-half)/u for (_,u),c in zip(row,goal)))
                assert least<sup or (least==sup and closed)
                picked = (least+sup)/2
                for (l,u),c in zip(row,goal):
                    assert int(picked*l+half)<=c<=int(picked*u+half)
            return True
        if last is not None:
            assert sum(goal)<last
        last = sum(goal)
        bounds = cuts


def run():
    tiny = [(Q(50,99),),(Q(50,101),),(Q(1,4),),(Q(3,4),),(Q(1000,2121),)]
    for x,y,box,m in product(tiny,tiny,(FIXED,FREE),(1,3)):
        for a,b in ((x,y),(x+y,y+x),(x+tiny[2],y+tiny[3])):
            assert upper(a,b,m,box)==brute(a,b,m,box)
    table = panels()
    for n,box,bits in product((4,5),(FREE,FIXED),(8,10,12)):
        exact = {k:tuple(map(Q,v[:,:n].ravel().tolist())) for k,v in table.items()}
        count = 0
        for a,b in product(list(exact.values())[:6],list(exact.values())[6:]):
            m = (1<<bits)-1
            ok = upper(a,b,m,box)
            assert ok==(rounded(a,b,m,box) is not None)
            count += ok
        print(n,'fixed' if box==FIXED else 'bounded',bits,count)
    print('PASS 300 tiny and 432 panel decisions')

if __name__=='__main__':
    run()
