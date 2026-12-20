"""Rational checks on five azimuth nodes and high precision modeling on seven."""
from fractions import Fraction as F
from itertools import combinations, product
from math import prod
from decimal import Decimal as D, localcontext


def divided(x,y):
    if len(x)==1:
        return y[0]
    return (divided(x[1:],y[1:])-divided(x[:-1],y[:-1]))/(x[-1]-x[0])


def rational_tests():
    count = 0
    for shape,f in [('flat',lambda t:F(1)),
                    ('rising',lambda t:2+t),
                    ('falling',lambda t:3-t),
                    ('cubic',lambda t:(1+t*t-t**3/8)/10)]:
        for k in range(1,5):
            for x in combinations([F(i,2) for i in range(5)],k+1):
                y = list(map(f,x))
                w = [1/prod(a-b for b in x if b!=a) for a in x]
                v = sum(a*b for a,b in zip(w,y))
                assert v==divided(x,y)
                if shape=='cubic':
                    assert (v>0 if k<=2 else v==F(-1,80) if k==3 else v==0)
                else:
                    assert v==({'flat':0,'rising':1,'falling':-1}[shape] if k==1 else 0)
                if v<0:
                    cost = sum(abs(a)*b for a,b in zip(w,y))
                    def best(r):
                        return divided(x,[b*(1+r if a>0 else 1-r) for a,b in zip(w,y)])
                    assert best(-v/cost)==0 and best(-v/cost*F(999,1000))<0
                count += 1
    return count


def angular_tests():
    with localcontext() as ctx:
        ctx.prec = 80
        angles = [1-D(3).sqrt()/2, D('.5'), D(1), D('1.5'), 1+D(3).sqrt()/2]
        x = [D(0),*angles,D(2)]
        count = 0
        for u,v,width,f0 in product([D(3).sqrt()/2,D('.5')],[D('.2'),D('.5'),D('.7')],
                                    map(D,('.05','.25','.8','1')),map(D,('0','.04','1'))):
            def response(t):
                z = 1+u*v+((1-u*u)*(1-v*v)).sqrt()*(1-t)
                c = (u+v)**2/(2*z)
                lobe = (width/(1+(width*width-1)*c))**2
                d = (1-width*width)*(u+v)**2/2
                assert abs(lobe-(width*(1+d/(z-d)))**2)<D('1e-60')
                return D('.1')+lobe*(f0+(1-f0)*(1-(z/2).sqrt())**5)
            values = list(map(response,x))
            for k in range(1,7):
                for ids in combinations(range(len(x)),k+1):
                    diff = divided([x[i] for i in ids],[values[i] for i in ids])
                    assert diff>=-D('1e-60')
                    count += 1
        return count


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print('PASS',rational_tests(),'rational subsets and',angular_tests(),'GGX divided differences')
