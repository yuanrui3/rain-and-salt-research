"""Same five passes and same two local recovery clocks under both schedules."""
from fractions import Fraction as F
from visits import replay

P = F(1,2)
ONE = F(1)
SITE_WEIGHTS = (F(8,9),F(1,9))
CLOCKS = ((ONE,P,ONE,ONE),(ONE,ONE,P,ONE))
HISTORIES = {'batch':(2,)*5,'spaced':(0,1,2,3,4)}


def average(values,weights=SITE_WEIGHTS):
    return sum(w*v for w,v in zip(weights,values,strict=True))


def channels(visits,clocks=CLOCKS,p=P):
    unit = 1-p**len(visits)
    return tuple(tuple(replay(visits,clock,p,j)/unit for j in (1,2)) for clock in clocks)


def decompose(sites,weights=SITE_WEIGHTS):
    a,b = [average(column,weights) for column in zip(*sites,strict=True)]
    quadratic = average([x*x for x,_ in sites],weights)
    within = average([y-x*x for x,y in sites],weights)
    between = average([(x-a)**2 for x,_ in sites],weights)
    assert b-a*a==within+between and b-quadratic==within
    return a,b,b-a*a,within,between,quadratic


def example():
    print('timing A1 A2 B1 B2 pooled1 pooled2 pooled_gap within between quadratic')
    for name,v in HISTORIES.items():
        sites = channels(v)
        print(name,*sites[0],*sites[1],*decompose(sites))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    example()
