"""Shared simultaneous diffuse lights versus mixing separately scored lamps."""
from fractions import Fraction as F
from itertools import permutations
from math import isqrt
import numpy as np
import shared_mass as s

LAMPS = ((3,0,4),(-3,0,4),(0,3,4),(0,-3,4))
Z = (0,0,5)


def select(labels,scores,images):
    data = s.m.influence.collect(scores,images)
    u = F(1,len(labels))
    rows = [[sign*(F(float(b))-F(float(a))) for a,b in zip(data['main',name],data['both',name],strict=True)]
            for sign,name in zip(s.SIGNS,s.m.folds.CHANNELS,strict=True)]
    initial = [sum(r)*u for r in rows]
    possible = []
    for block in s.m.groups(labels):
        for i,j in permutations(block,2):
            accepted = s.interval(initial,[r[i]-r[j] for r in rows],u)
            if accepted:
                low,high,_ = accepted
                possible.append((low,-high,i,j))
    assert len(possible)==36
    _,_,i,j = min(possible)
    weights = [u]*len(labels)
    weights[i] -= F(483,100000)
    weights[j] += F(483,100000)
    assert labels[i]==labels[j] and min(weights)>0 and max(weights)<2*u
    assert [s.m.folds.dot(weights,r)>0 for r in rows]==[True,True,True,False,False]
    return [u]*len(labels),weights


def poly(p,t):
    a,b,c = p
    return (a*t+b)*t+c


def brackets(p):
    a,b,c = map(F,p)
    if not a:
        if not b or not 0 < -c/b < 1:
            return []
        return [(-c/b,-c/b)]
    disc = b*b-4*a*c
    if disc<0:
        return []
    if not disc:
        t = -b/(2*a)
        return [(t,t)] if 0<t<1 else []
    # Solve (t-h)^2 = r with a directed rational square-root enclosure.
    h,r = -b/(2*a),disc/(4*a*a)
    scale = 10**16
    k = isqrt(r.numerator*scale**2//r.denominator)
    lo = F(k,scale)
    hi = lo if lo*lo==r else lo+F(1,scale)
    out = []
    for x,y in ((h-hi,h-lo),(h+lo,h+hi)):
        if y<=0 or x>=1:
            continue
        assert 0<x<=y<1 and poly(p,x)*poly(p,y)<=0
        out.append((x,y))
    return out


def mismatch(p,q):
    ends = sorted(set([(F(0),F(0)),(F(1),F(1))]+brackets(p)+brackets(q)))
    length = F(0)
    for (_,l),(r,_) in zip(ends,ends[1:]):
        assert l<r
        mid = (l+r)/2
        if poly(p,mid)*poly(q,mid)<0:
            length += r-l
    return length,length+sum(y-x for x,y in ends)


def moments(field,weights):
    # Rescale every stored component to an integer, exactly.
    parts = [float(x).as_integer_ratio() for x in field.flat]
    den = max(b for _,b in parts)
    raw = np.array([a*(den//b) for a,b in parts],dtype=object).reshape(field.shape)
    assert all(np.all(raw@lamp>0) for lamp in (*LAMPS,Z))
    contrast = (raw[:,2]-raw[:,3])-(raw[:,0]-raw[:,1])
    output = []
    for w in weights:
        second = [[sum(weight*int(np.sum(v[:,i]*v[:,j])) for v,weight in zip(contrast,w,strict=True))
                   /(den**2*16*25) for j in range(3)] for i in range(3)]
        output.append(second)
    return output


def forms(matrix,lamp):
    def at(x,y):
        return sum(matrix[i][j]*x[i]*y[j] for i in range(3) for j in range(3))
    start,end,cross = at(Z,Z),at(lamp,lamp),at(Z,lamp)
    return (start+end-2*cross,2*(cross-start),start),(F(0),end-start,start)


def cases():
    labels,scores,images = s.m.influence.predictions()
    weights = select(labels,scores,images)
    inputs = {arm:s.m.influence.packing.channels(q,image) for (arm,q,_,_),image in zip(scores,images[1:])
              if arm in ('main','both')}
    for index,mode in enumerate(('byte','continuous')):
        fields = [inputs[key][index][...,:3] for key in ('main','both')]
        assert all(x.shape==(164,4,16,3) for x in fields)
        lower,higher = [moments(x,weights) for x in fields]
        for j,kind in enumerate(('uniform','transfer')):
            matrix = [[higher[j][i][k]-lower[j][i][k] for k in range(3)] for i in range(3)]
            for tag,lamp in zip(('E','W','N','S'),LAMPS,strict=True):
                yield mode,kind,tag,forms(matrix,lamp),fields,weights[j],lamp


def format_row(mode,kind,tag,polys):
    def signs(p):
        return ''.join(s.m.folds.direction(poly(p,t)) for t in (0,F(1,2),1))
    def roots(p):
        return ','.join(f'{float((x+y)/2):.10f}' for x,y in brackets(p)) or '-'
    lo,hi = mismatch(*polys)
    assert hi-lo<F(1,10**12) and (lo>0 or hi<F(1,10**12))
    return ' '.join([mode,kind,tag,*map(signs,polys),*map(roots,polys),f'{float(lo):.10f}'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for case in cases():
        print(format_row(*case[:4]))
