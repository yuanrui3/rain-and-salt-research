"""Loss from applying a yield threshold once per loaded-pressure window."""
from math import isfinite,fsum

PERIODS = (1,8,9,10,16,17,33,50)


def shortfall(values,period,phase):
    if type(period) is not int or type(phase) is not int or not 0<=phase<period:
        raise ValueError('partition')
    if not values or not all(v is None or
            (type(v) in (int,float) and isfinite(v) and v>0) for v in values):
        raise ValueError('pressure sequence')
    stops = [0,*range(phase or period,len(values),period),len(values)]
    differences = []
    for i,j in zip(stops,stops[1:]):
        active = [p for p in values[i:j] if p is not None]
        summed = fsum(max(p-1000,0) for p in active)
        pooled = max(fsum(active)-1000*len(active),0)
        differences.append(summed-pooled)
    return .0001*fsum(differences)


def summary(values):
    for k in PERIODS:
        errors = [shortfall(values,k,p) for p in range(k)]
        yield k,min(errors),max(errors),sum(x>1e-9 for x in errors)
    x = shortfall(values,len(values),0)
    yield 'whole',x,x,int(x>1e-9)
