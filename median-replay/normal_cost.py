"""Translate ambient squared error to unit-normal squared error before pooling."""
from math import sqrt,isfinite,fsum,hypot


def losses(p,d,normal,complement=None):
    if not (0<=p<=1 and 0<=d<=(2 if normal else 1)):
        raise ValueError('Invalid mixture')
    ambient = p*(1-p)*d*d
    if normal:
        if complement is None or not 0<=complement<=2 or abs(d*d+complement**2-4)>1e-14:
            raise ValueError('Supply the norm of the sum of the two unit targets')
        norm = hypot(2*p-1,sqrt(p*(1-p))*complement)
        free = 2*ambient/(1+norm)
    else:
        free = ambient
    median = min(p,1-p)*d*d
    assert ambient<=free+1e-14 and free<=median+1e-14
    assert median<=2*ambient+1e-14
    return ambient,free,median


def aggregate(rows):
    columns = [[],[],[]]
    squared = []
    masses = []
    for weight,p,d,complement in rows:
        if not isfinite(weight) or weight<0:
            raise ValueError('Negative or nonfinite mass')
        values = losses(p,d,True,complement)
        masses.append(weight)
        for dest,value in zip(columns,values,strict=True):
            dest.append(weight*value)
        squared.append(weight*values[1]**2)
    if abs(fsum(masses)-1)>1e-14:
        raise ValueError('Expected a complete distribution')
    a,f,m = map(fsum,columns)
    second = fsum(squared)
    assert abs(f-a-second/4)<1e-14
    return a,f,m,second-f*f
