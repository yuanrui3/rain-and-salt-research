"""Replay tabulated drift with decimal encoding and a three-direction quadrature."""
from decimal import Decimal, localcontext, ROUND_HALF_UP
from math import sqrt
from pathlib import Path
import numpy as np


def packed(v,fmt):
    x,y,z = map(Decimal.from_float,map(float,v))
    scale = 127 if fmt=='U' else 508
    den = z if fmt=='S' else Decimal(1)
    a,b = [int((w*scale/den).to_integral_value(rounding=ROUND_HALF_UP)) for w in (x,y)]
    assert -127<=a<=127 and -127<=b<=127
    c = scale if fmt=='S' else sqrt(scale**2-a*a-b*b)
    return a,b,c


def restore(v,fmt):
    with localcontext() as ctx:
        ctx.prec = 100
        return np.array([packed(row,fmt) for row in v.reshape(-1,3)],dtype=float).reshape(v.shape)


def check(v,q):
    z = sqrt((1.5+sqrt(.5))/3)
    r = sqrt(1-z*z)
    ring = np.array(((0,r,z),(sqrt(3)*r/2,-r/2,z),(-sqrt(3)*r/2,-r/2,z)))
    def response(raw):
        unit = raw/np.sqrt(np.sum(raw*raw,axis=-1,keepdims=True))
        dots = np.einsum('ijkl,ml->ijkm',unit,ring)
        assert dots.min()>0
        return (np.einsum('ijkl,j->ikl',dots,[1,-1,-1,1]),
                np.linalg.norm(np.einsum('ijkl,j->ikl',unit,[1,-1,-1,1]),axis=-1)>1e-12)
    a,wet = response(v)
    b,stored = response(q)
    rms = [sqrt(np.mean(field**2))*1e6 for field in (a,b,b-a)]
    return rms,[int((wet & ~stored).sum()),int((~wet & stored).sum()),wet.size]


def audit():
    from score import observations
    entries,words = {},{}
    for arm,frost,a,b in observations():
        for fmt in 'SXU':
            qa,qb = restore(a,fmt),restore(b,fmt)
            words[frost,fmt,arm] = [int(np.any(qa!=qb,axis=-1).sum()),len(a)*64]
            for name,v,q in [('First',a,qa),('Second',b,qb)]:
                entries[name,'all',frost,fmt,arm] = check(v,q)
                entries[name,'omit30',frost,fmt,arm] = check(np.delete(v,30,0),np.delete(q,30,0))
    assert len(entries)==48 and len(words)==12
    comparisons = set()
    seen = set()
    for line in Path(__file__).with_name('StorageResults.md').read_text().splitlines():
        if line.startswith('## '):
            name = line.split()[1]
        if not line.startswith(('| all |','| omit30 |','| byte |','| continuous |')):
            continue
        cells = [x.strip() for x in line.split('|')[1:-1]]
        if len(cells)==5:
            assert words.pop(tuple(cells[:3]))==list(map(int,cells[3:]))
        elif len(cells)==10:
            key = (name,*cells[:4])
            vals,counts = entries[key]
            assert key not in seen and list(map(int,cells[7:]))==counts
            seen.add(key)
            np.testing.assert_allclose(list(map(float,cells[4:7])),vals,rtol=0,atol=5.01e-7)
        else:
            key = (name,*cells[:3])
            a,b = [entries[key+(arm,)][0] for arm in ('main','both')]
            gaps = [b[i]-a[i] for i in (0,1)]
            np.testing.assert_allclose(list(map(float,cells[3:5])),gaps,rtol=0,atol=5.01e-7)
            assert cells[5:7]==['tie' if abs(g)<=1e-4 else 'increase' if g>0 else 'decrease' for g in gaps]
            assert cells[7:]==['yes' if x[0]-x[2]>1e-6 else 'no' for x in (a,b)]
            comparisons.add(key)
    assert len(comparisons)==24 and seen==set(entries) and not words
    print('Independent decimal and ring audit matched 48 rows, 24 comparisons and 12 word counts.')


if __name__=='__main__':
    audit()
