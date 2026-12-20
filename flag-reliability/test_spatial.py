"""Invented integer geometries and surfaces. No model outputs."""
from itertools import product
from math import isqrt

from spatial import enclosure, overlap, radicals, sign, squared, widths


def check():
    for a,b,d in product(range(13),range(13),range(-6,7)):
        result = radicals(a,b,d)
        if result==0:
            assert (a==b and d==0) or (isqrt(a)**2==a and isqrt(b)**2==b
                                       and isqrt(a)-isqrt(b)==d)
        else:
            assert result==sign(a**.5-b**.5-d)
    for x,y,z in product(range(-5,6),repeat=3):
        norms,result = squared([x],[y],[z])
        assert enclosure(norms,0)==(overlap(x,y,z),)*2
        assert result==sign(abs(x)+abs(x+y-z)-abs(x+y)-abs(x-z))
    for numbers in product(range(-2,3),repeat=6):
        r,u,v = numbers[:2],numbers[2:4],numbers[4:]
        norms,result = squared(r,u,v)
        low,high = enclosure(norms,32)
        assert result==(1 if low>0 else -1 if high<0 else 0)
    # Negative dot product yet a negative mixed coefficient.
    assert squared((-2,-2),(-2,-2),(-1,2))[1]==-1
    assert squared([0,0],[1,1],[-1,-1])[1]==0
    for rows,want in [([[1,-1],[1,-1]],(0,0,4,4)),
                      ([[1,1],[-1,-1]],(0,4,4,0)),
                      ([[2],[3]],(5,5,5,0)),
                      ([[0,0],[0,0]],(0,0,0,0))]:
        assert widths(rows)==want
    assert radicals((10**70+1)**2+1,10**140,1)==1
    assert radicals((10**70+1)**2-1,10**140,1)==-1
    print('PASS scalar overlap, 15625 vector triples, near ties and nested widths')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
