"""Check exact rounding intervals and independently eliminate the same keys."""
from fractions import Fraction as F
import numpy as np
from drift_order_arithmetic import D, MODES, HERE, SCALE, normalize, options, get_fields, model
from test_drift_order_unit import independent, contrast


def inside(y,num,den,root=False):
    # Test (num/den) against midpoints of y and its two neighbors.
    kind = y.dtype.type
    prev = np.nextafter(y,kind(-np.inf))
    nxt = np.nextafter(y,kind(np.inf))
    even = (y.view(np.uint16 if kind==np.float16 else np.uint32)&1)==0
    for a,side in [(prev,1),(nxt,-1)]:
        for v,w,n,d,e in zip(y,a,num,den,even,strict=True):
            m = int(float(v)*D)+int(float(w)*D)
            assert d>0
            if root:
                assert m>=0
                error = n*(2*D)**2-d*m*m
            else:
                error = n*2*D-d*m
            assert error*side>0 or (error==0 and e)


def scaled(a):
    return [int(float(x)*D) for x in a]


def verify(data,kind):
    x = np.array(data).T.astype(np.float64)/SCALE
    v = x.astype(kind)
    assert np.array_equal(x,v)
    one = [D]*len(data)
    sq = v*v
    for a,b in zip(v,sq,strict=True):
        inside(b,[z*z for z in scaled(a)],[D*D]*len(data))
    t = sq[0]
    for a in sq[1:]:
        b = t+a
        inside(b,[p+q for p,q in zip(scaled(t),scaled(a),strict=True)],one)
        t = b
    root = np.sqrt(t)
    inside(root,scaled(t),one,True)
    result = v/root
    for a,b in zip(v,result,strict=True):
        inside(b,scaled(a),scaled(root))
    mode = 'half' if kind==np.float16 else 'wide'
    assert np.array_equal(normalize(np.array(data).T,mode),result)
    if mode=='wide':
        packed = result.astype(np.float16)
        for a,b in zip(result,packed,strict=True):
            inside(b,scaled(a),one)
        assert np.array_equal(normalize(np.array(data).T,'repack'),packed)


from itertools import product
from drift_order_round import enclose
fields,_,arms = get_fields(True)
table,rows,g = model(fields,arms)
values = [[tuple(map(float,t[j,:3])) for t in table] for j in range(16)]
data = []
for site in values:
    for v in site:
        data.extend(product(*(sorted(set(enclose(x)[::2])) for x in v)))
assert len(data)==23928
with np.errstate(under='ignore'):
    for kind in (np.float16,np.float32):
        verify(data+[(0,-SCALE,0),(1,-1,SCALE)],kind)
    inside(np.array([1.,-1.,0.],dtype=np.float16),[2049,-2049,1],[2048,2048,2**25])
report = (HERE/'drift-order-arithmetic.txt').read_text().splitlines()
assert report[0]==f'denominator {D*D*164*16} error_scale {D}'
for mode,line in zip(MODES,report[2:],strict=True):
    totals = [0]*3
    counts = [0]*4
    for v in values:
        opts,near,_,_ = options(v,mode)
        low,high = independent(opts,g)
        counts[0 if low>0 else 1 if high<0 else 2 if low<0<high else 3] += 1
        nominal = sum(s*contrast(row,near) for s,row in rows)
        totals = [a+b for a,b in zip(totals,[low,high,nominal],strict=True)]
    parts = line.split()
    assert parts[0]==mode and list(map(int,parts[1:9]))==totals+counts+[len(data)]
    bound = F(int(parts[9]),D)
    assert int(parts[10])==int(bound<=F(1,2**17))
    if mode=='raw':
        baseline = (HERE/'drift-order-round.txt').read_text().splitlines()[3].split()
        assert totals==[int(baseline[i])*(D//SCALE)**2 for i in (1,5,3)]
    # For z/D and input y, compare the squared distance with b²/D²
    # by isolating the positive term 2D(z·y)/||y|| and squaring.
    b = int(parts[9])
    smaller = b-D//10**12
    assert smaller>0
    exceeds = False
    for y,result in zip(data,normalize(np.array(data).T,mode).T,strict=True):
        z = scaled(result)
        n = sum(int(x)**2 for x in y)
        p = 2*D*sum(i*int(j) for i,j in zip(z,y,strict=True))
        c = D*D+sum(i*i for i in z)
        assert p>0 and c>b*b and (c-b*b)**2*n>=0
        assert (c-b*b)**2*n<=p*p
        exceeds |= (c-smaller*smaller)**2*n>p*p
    assert exceeds

article = (HERE/'DriftOrderArithmetic.md').read_text()
for line,label in zip(report[2:],('Binary32','Binary32 then half','Half throughout','Raw half'),strict=True):
    parts = line.split()
    scores = [f'{int(x)/(D*D*164*16):.6e}' for x in parts[1:4]]
    assert '| '+' | '.join([label,*scores,parts[6]])+' |' in article
    assert (parts[10]=='1')==(parts[0]=='wide')
    assert int(parts[3])>0 and int(parts[8])==23928
assert '23,928' in article and 'nearest-even input control remained positive' in article
