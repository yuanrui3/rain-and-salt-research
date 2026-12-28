"""Full-symbol bounds and a separate finite panel for a discrete pulse menu."""
from decimal import Decimal as D,localcontext
from delayed_time import F,limits,critical,A,B,AGE

CLOCK = range(1800,7201,10)


def certify():
    # At 1800, pre-pulse ice bounds any post-pulse depth.
    x = (F(1,15)+A/3600)/F(5,4)
    assert 0<x<1 and 255*3*x*x<10
    assert AGE>F(2,3600)
    center = [limits(t,F(1800)) for t in CLOCK[1:]]
    assert all(None not in pair for pair in center)
    passed = []
    for k in range(3,10):
        radius = F(1,10**k)
        a,b = 1800-radius,1800+radius
        assert critical(a)[1]<critical(b)[0]
        changed = unresolved = 0
        for t,c in zip(CLOCK[1:],center,strict=True):
            left,right = limits(t,a),limits(t,b)
            if None in left or None in right:
                unresolved += 1
                continue
            assert all(x>=y>=z for x,y,z in zip(left,c,right))
            changed += not left==c==right
        print('exponent',k,'changed',changed,'unresolved',unresolved)
        if not changed and not unresolved:
            passed.append(k)
    cold,warm = zip(*center)
    return passed[0],((0,0),*cold),((0,0),*warm)


def code(depth,rime):
    def smooth(x):
        y = min(D(1),max(D(0),x))
        return y*y*(3-2*y)
    u = int(255*smooth(depth/D('1.25'))+D('.5'))
    v = int(D('216.75')*rime*smooth(depth/D('1.6'))+D('.5'))
    return (min(u,240),v) if u>10 and v else (0,0)


def simulate(q,t,cold):
    # Solve directly in hours from the initial heat, without effective clocks.
    a,b,p = D(6343)/8500,D(41652)/104650,D(1)/15
    rate,target = D('.23'),D('.8')
    heat = a*((b*(q/3600-p/a)).exp()-1)/b
    freeze = (1+b*heat/a).ln()/b
    age = t/3600-freeze
    assert age>0
    residual = p-a*age
    assert (residual<0)==cold and abs(residual)>D('1e-20')
    rime = target*(1-(-rate*age).exp()) if cold else D(0)
    delay = (1+b*residual/a).ln()/b if not cold else D(0)
    decay = (-rate/360).exp()
    gap = None
    for s in CLOCK:
        if s<t:
            elapsed = D(s)/3600-freeze
            assert elapsed>0
            yield code(a*elapsed,target*(1-(-rate*elapsed).exp()))
        else:
            elapsed = (s-t)/3600-delay
            if elapsed<0:
                yield (0,0)
                continue
            gap = (target-rime)*(-rate*elapsed).exp() if gap is None else gap*decay
            yield code(a*elapsed-min(residual,D(0)),target-gap)


def distance(x,y):
    return sum(a!=b for a,b in zip(x,y,strict=True))


def check():
    k,left,right = certify()
    assert distance(left,right)==351 and len(left)==541
    hybrid = list(left)
    ids = [i for i in range(len(left)) if left[i]!=right[i]]
    for i in ids[:175]:
        hybrid[i] = right[i]
    assert (distance(left,hybrid),distance(right,hybrid))==(175,176)
    print('common prediction errors',distance(left,hybrid),distance(right,hybrid))
    for n in (1,2,256,2000):
        print('choices',n,'messages',n+1,'bits',n.bit_length())
    with localcontext() as ctx:
        ctx.prec = 55
        r = D(1).scaleb(-k)
        for n in (2,5,32):
            signatures = set()
            for i in range(n+1):
                q = 1800-r+2*r*i/n
                labels = []
                for j in range(n):
                    t = 1800-r+r*(2*j+1)/n
                    actual = tuple(simulate(q,t,i<=j))
                    assert actual==(left if i<=j else right)
                    labels.append(actual==left)
                signatures.add(tuple(labels))
            assert len(signatures)==n+1
            print('checked',n,len(signatures),n*(n+1)*len(CLOCK))


if __name__=='__main__':
    check()
