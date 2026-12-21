"""Read the archive independently using rotations in a tangent plane."""
from decimal import Decimal as D, localcontext
from pathlib import Path
from visit_verify import unpack
from visit_stream import encode
from pole_mask import write

HERE = Path(__file__).resolve().parent
ZERO = D(0)
K = (ZERO,ZERO,D(1))
EPS = D('1e-12')
TOL = D('1e-14')
TIMES = {'Early':[2,3,8,14],'Late':[2,7,8,14]}


def bit(n):
    return tuple(n)==(0.,0.,1.)


def history(source,mode):
    # The original stamp audit additionally requires no terminal ties.
    # A separate invented check contains a tie with two agreeing digits.
    length,images,ties = unpack(source,mode)
    assert all(a==b for _,_,_,a,b in ties)
    raw,_ = encode(source,mode)
    assert length==len(raw)
    masks = bytearray(112)
    for j,field in enumerate(source):
        for i,n in enumerate(field):
            if bit(n):
                masks[28*j+i//8] |= 1<<(i%8)
    assert write(source,mode)==raw+bytes(masks)
    return images


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def square(a):
    return dot(a,a)


def sub(a,b):
    return tuple(x-y for x,y in zip(a,b,strict=True))


def scale(a,k):
    return tuple(x*k for x in a)


def cross(a,b):
    x,y,z = a
    u,v,w = b
    return y*w-z*v,z*u-x*w,x*v-y*u


def unit(a):
    v = tuple(D.from_float(float(x)) for x in a)
    assert v[2]>0
    return scale(v,1/square(v).sqrt())


def endpoints(e,m,r2):
    # cos(theta) from chord length. Rotate m in the tangent direction
    # that maximizes the dot product with e and in the opposite direction.
    c = 1-r2/2
    assert -1<=c<=1
    s = (1-c*c).sqrt()
    tangent = cross(cross(m,e),m)
    norm = square(tangent).sqrt()
    if norm<D('1e-40'):
        tangent = cross(m,(D(1),ZERO,ZERO))
        norm = square(tangent).sqrt()
    arc = scale(tangent,s/norm)
    def change(n):
        assert abs(square(n)-1)<D('1e-35')
        error = sub(m,n)
        assert abs(square(error)-r2)<D('1e-35')
        return r2-square(sub(error,e))
    middle = scale(m,c)
    low = change(sub(middle,scale(arc,-1)))
    high = change(sub(middle,arc))
    assert low<=high+D('1e-35')
    # Signed test for reaching or crossing the horizon without subtracting
    # two nearly equal vertical coordinates.
    horizon = c<=0 or c*c<=m[0]*m[0]+m[1]*m[1]
    return low,high,horizon


def independent(source,a,b):
    k=e2=r2=product=low=high=observed=ZERO
    letters = []
    for left,right,v,w in zip(*source,a,b,strict=True):
        i,j = bit(left),bit(right)
        x,y,u,m = map(unit,(left,right,v,w))
        raw = sub(sub(m,u),sub(y,x))
        corrected = sub(sub(K if j else m,K if i else u),sub(y,x))
        delta = square(corrected)-square(raw)
        observed += delta
        if i==j:
            value = -square(sub(u,m)) if i else ZERO
            assert abs(delta-value)<=TOL
            k += value
            letters.append('.')
            continue
        if j:
            u,m = m,u
            x,y = y,x
        assert x==K
        e = sub(u,K)
        ee,rr = square(e),square(sub(m,y))
        lo,hi,horizon = endpoints(e,m,rr)
        assert lo-TOL<=delta<=hi+TOL
        assert hi<=2*(ee*rr).sqrt()-ee+TOL
        if not horizon:
            assert lo<=-ee+TOL
        e2 += ee
        r2 += rr
        product += (ee*rr).sqrt()
        low += lo
        high += hi
        code = 'I' if hi < -EPS else 'H' if lo>EPS else 'U'
        letters.append(code.lower() if horizon else code)
    assert len(letters)==221
    sites = ''.join(letters)
    upper = sites.upper()
    counts = [221-sites.count('.'),*(upper.count(x) for x in 'IHU'),
              sum(x.islower() for x in sites)]
    p = (k-e2+2*(e2*r2).sqrt())/221
    l = (k-e2+2*product)/221
    lower,cap = (k+low)/221,(k+high)/221
    actual = observed/221
    assert lower-TOL<=actual<=cap+TOL and cap<=l+TOL and l<=p+TOL
    result = ('pooled' if p < -EPS else 'lengths' if l < -EPS else
              'circle' if cap < -EPS else 'none')
    return [k,e2,r2,p,l,lower,cap,actual],counts,result,sites


def verify(label,maps,baseline,lines):
    with localcontext() as ctx:
        ctx.prec = 56
        for mode in ('Independent','Commit','Preview','Clear'):
            for name,visits in TIMES.items():
                a,b = [history([maps[t][j] for t in visits],mode) for j in (0,1)]
                for t,x,y in zip(visits,a,b,strict=True):
                    key = label,mode,name,t
                    values,counts,status,sites = independent(maps[t],x,y)
                    assert abs(values[-1]-D(str(baseline[key])))<=TOL
                    row = next(lines).split()
                    assert row[:9]==list(map(str,(*key,*counts))),key
                    assert row[17:]==[status,sites],key
                    for actual,want in zip(row[9:17],values,strict=True):
                        assert D(actual).is_finite() and abs(D(actual)-want)<=TOL,(key,actual,want)
                    if key==('analytic','Commit','Early',8):
                        assert next(lines).split()==['primary',status]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from trace import inputs
    reference = {(m,t):v.copy() for t,m,v in inputs()}
    baseline = {}
    for row in (HERE/'pole.txt').read_text().splitlines():
        w = row.split()
        if w[0]=='cell':
            key = (*w[1:4],int(w[4]))
            assert key not in baseline
            baseline[key] = D(w[8])**2-D(w[7])**2
    assert len(baseline)==96
    lines = iter((HERE/'circle.txt').read_text().splitlines())
    for m in ('analytic','table','neural'):
        verify(m,{t:reference[m,t] for t in (2,3,7,8,14)},baseline,lines)
    assert next(lines,None) is None
    print('PASS 96 cells, 21216 site labels and 56-digit tangent rotations')
