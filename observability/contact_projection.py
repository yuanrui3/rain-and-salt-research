"""One-dimensional camera registration control with a stipulated displacement."""
from fractions import Fraction as F
from itertools import combinations,product

ANCHORS = (-100,50,100)
DEPTH = F(209903,10**6)  # mm
FOCAL = 1920
ANGLES = ((F(0),F(1)),(F(3,5),F(4,5)),(F(4,5),F(3,5)))
ERRORS = (F(0),F(1,64),F(1,16),F(1,4))


def project(d,s,c,D):
    assert s*s+c*c==1
    def image(x,z):
        dx,dz = x-s*D,z-c*D
        depth = -s*dx-c*dz
        u = FOCAL*(c*dx-s*dz)/depth
        assert depth>0 and abs(u)<FOCAL
        return u
    obs = tuple(image(x,0) for x in ANCHORS)
    target = image(0,-d)
    assert target==FOCAL*s*d/(D+c*d) and image(0,0)==0
    assert obs==tuple(FOCAL*c*x/(D-s*x) for x in ANCHORS)
    return obs,target


def fit(values,mid=50):
    a,b,c = values
    if not -100<mid<100 or not a<b<c:
        raise ValueError('ordered, distinct anchors required')
    k = F(100+mid,100-mid)*(c-b)/(b-a)
    assert k>0
    def apply(x):
        assert -100<=x<=100
        return a+(c-a)*(100+x)/(100+x+k*(100-x))
    assert tuple(map(apply,(-100,mid,100)))==values
    return apply


def det(u,v,w):
    return (u[0]*(v[1]*w[2]-v[2]*w[1])
            -u[1]*(v[0]*w[2]-v[2]*w[0])
            +u[2]*(v[0]*w[1]-v[1]*w[0]))


def vertices(coordinates,delta):
    # map = (ax+b)/(1+gx). Encode both ends of each interval separately.
    planes = []
    for x,u in coordinates:
        for v in (u-delta,u+delta):
            planes.append((F(x),F(1),-x*v,v))
    planes.extend([(0,0,F(1),F(1,100)),(0,0,F(1),F(-1,100))])
    for rows in combinations(planes,3):
        cols = list(zip(*rows))
        z = det(*cols[:3])
        if z==0:
            continue
        a,b,g = (det(*(cols[:j]+[cols[3]]+cols[j+1:3]))/z for j in range(3))
        if abs(g)>=F(1,100) or a<=b*g:
            continue
        if all(abs(a*x+b-u*(1+g*x))<=delta*(1+g*x) for x,u in coordinates):
            yield b


def check(values,t,e):
    # Two explanations can share a reading iff all predictions differ by <=2e.
    a,b,c = values
    delta = 2*e
    assert a+delta<t-delta and t+delta<b-delta and b+delta<c-delta
    assert fit(values)(0)==0 and t>=0
    frozen = t<=delta
    def verify(fn,sites):
        for x,y in sites:
            pred = fn(x)
            reading = (pred+y)/2
            assert abs(reading-pred)<=e and abs(reading-y)<=e
    anchor_sites = tuple(zip(ANCHORS,values))
    full = anchor_sites+((0,t),)
    few = ((-100,a),(0,t),(100,c))
    if frozen:
        verify(fit(values),full)
    # The two fixed outer anchors and the target determine a projectivity.
    verify(fit((a,t,c),0),few)
    assert any(True for _ in vertices(few,delta))
    high = fit((a+delta,b+delta,c-delta))
    maximum = high(0)
    assert maximum==max(vertices(anchor_sites,delta))
    assert maximum==max(fit(triple)(0) for triple in product(
        (a-delta,a+delta),(b-delta,b+delta),(c-delta,c+delta)))
    match = t<=maximum+delta
    assert match==any(True for _ in vertices(full,delta))
    if match:
        # Blend the two projective coefficient triples with unit denominator
        # at X=0. At every anchor the image stays between the two images.
        fraction = min(t,maximum)/maximum if maximum else F(0)
        def homogeneous(x,h):
            u,v,w = a+h,b+h,c-h
            k = 3*(w-v)/(v-u)
            z = (100+x+k*(100-x))/(100*(1+k))
            return u*z+(w-u)*(100+x)/(100*(1+k)),z
        def witness(x):
            u,v = homogeneous(x,F(0))
            p,q = homogeneous(x,delta)
            return ((1-fraction)*u+fraction*p)/((1-fraction)*v+fraction*q)
        verify(witness,full)
    assert not frozen or match
    return frozen,match,maximum


def controls():
    ideal = tuple(map(F,ANCHORS))
    assert check(ideal,F(0),F(0))[:2]==(True,True)
    assert check(ideal,F(1),F(0))[:2]==(False,False)
    e = F(1,16)
    edge = check(ideal,F(0),e)[2]+2*e
    assert check(ideal,edge,e)[:2]==(False,True)
    assert check(ideal,edge+F(1,10**12),e)[:2]==(False,False)
    assert check(ideal,2*e,e)[0]
    try:
        fit((F(1),F(1),F(2)),0)
    except ValueError:
        pass
    else:
        raise AssertionError('duplicate projected positions accepted')


def main():
    print('distance_mm sine offset_px e_px max_flat_px known three two')
    for D,(s,c) in product((500,1500,5000),ANGLES):
        values,t = project(DEPTH,s,c,D)
        for e in ERRORS:
            known,free,top = check(values,t,e)
            flags = ['overlap' if flag else 'separate' for flag in (known,free,True)]
            print(D,s,'%.9f'%t,e,'%.9f'%top,*flags)


if __name__=='__main__':
    controls()
    main()
